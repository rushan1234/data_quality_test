# -*- coding: utf-8 -*-
"""
MySQL helper for data quality testing.
Supports querying, comparing, and reconciling data across MySQL databases.
"""
import pymysql
from contextlib import contextmanager
from config import config


class MySQLHelper:
    """MySQL operations helper."""

    def __init__(self, host=None, port=None, user=None, password=None,
                 database=None, charset=None):
        self.host = host or config.mysql_host
        self.port = port or config.mysql_port
        self.user = user or config.mysql_user
        self.password = password or config.mysql_password
        self.charset = charset or config.mysql_charset
        self.database = database

    @contextmanager
    def get_connection(self, database=None):
        """Context manager for MySQL connections."""
        conn = pymysql.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=database or self.database,
            charset=self.charset,
            cursorclass=pymysql.cursors.DictCursor
        )
        try:
            yield conn
        finally:
            conn.close()

    def execute(self, sql, params=None, database=None):
        """Execute a single SQL and return affected rows."""
        with self.get_connection(database) as conn:
            with conn.cursor() as cursor:
                affected = cursor.execute(sql, params)
                conn.commit()
                return affected

    def query_one(self, sql, params=None, database=None):
        """Execute query and return one row as dict."""
        with self.get_connection(database) as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchone()

    def query_all(self, sql, params=None, database=None):
        """Execute query and return all rows as list of dicts."""
        with self.get_connection(database) as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchall()

    def query_count(self, table, where=None, database=None):
        """Get row count of a table, optionally with a WHERE clause."""
        sql = f"SELECT COUNT(*) AS cnt FROM {table}"
        if where:
            sql += f" WHERE {where}"
        result = self.query_one(sql, database=database)
        return result["cnt"]

    def query_aggregate(self, table, column, func="SUM", where=None, database=None):
        """Run an aggregate function on a column: SUM, AVG, COUNT, MIN, MAX."""
        sql = f"SELECT {func}({column}) AS agg_val FROM {table}"
        if where:
            sql += f" WHERE {where}"
        result = self.query_one(sql, database=database)
        return result["agg_val"]

    def query_null_count(self, table, column, database=None):
        """Count NULL values in a column."""
        sql = f"SELECT COUNT(*) AS cnt FROM {table} WHERE {column} IS NULL"
        result = self.query_one(sql, database=database)
        return result["cnt"]

    def query_distinct_count(self, table, column, database=None):
        """Count distinct values in a column."""
        sql = f"SELECT COUNT(DISTINCT {column}) AS cnt FROM {table}"
        result = self.query_one(sql, database=database)
        return result["cnt"]

    def query_duplicate_count(self, table, column, database=None):
        """Count rows that have duplicate values in a column."""
        sql = (
            f"SELECT COUNT(*) AS cnt FROM ("
            f"  SELECT {column} FROM {table} GROUP BY {column} HAVING COUNT(*) > 1"
            f") t"
        )
        result = self.query_one(sql, database=database)
        return result["cnt"]

    def compare_count(self, source_table, target_table, where=None,
                      source_db=None, target_db=None):
        """Compare row counts between source and target tables."""
        source_count = self.query_count(source_table, where, source_db)
        target_count = self.query_count(target_table, where, target_db)
        return {
            "source_count": source_count,
            "target_count": target_count,
            "match": source_count == target_count,
            "diff": abs(source_count - target_count)
        }

    def compare_aggregate(self, source_table, target_table, column,
                          func="SUM", where=None, source_db=None, target_db=None):
        """Compare aggregate values between source and target tables."""
        source_val = self.query_aggregate(source_table, column, func, where, source_db)
        target_val = self.query_aggregate(target_table, column, func, where, target_db)
        return {
            "source_value": source_val,
            "target_value": target_val,
            "match": source_val == target_val,
            "diff": abs((source_val or 0) - (target_val or 0))
        }

    def reconciliation(self, source_table, target_table, join_key,
                       check_columns=None, source_db=None, target_db=None):
        """
        End-to-end reconciliation between source and target tables.
        Returns mismatched rows.
        """
        if check_columns is None:
            check_columns = []

        # Check rows only in source
        sql_source_only = (
            f"SELECT s.{join_key} FROM {source_table} s "
            f"LEFT JOIN {target_table} t ON s.{join_key} = t.{join_key} "
            f"WHERE t.{join_key} IS NULL"
        )
        source_only = self.query_all(sql_source_only, database=source_db)

        # Check rows only in target
        sql_target_only = (
            f"SELECT t.{join_key} FROM {target_table} t "
            f"LEFT JOIN {source_table} s ON t.{join_key} = s.{join_key} "
            f"WHERE s.{join_key} IS NULL"
        )
        target_only = self.query_all(sql_target_only, database=target_db)

        # Check value mismatches
        mismatches = []
        if check_columns:
            conditions = " OR ".join(
                f"s.{col} != t.{col}" for col in check_columns
            )
            sql_mismatch = (
                f"SELECT s.{join_key} FROM {source_table} s "
                f"JOIN {target_table} t ON s.{join_key} = t.{join_key} "
                f"WHERE ({conditions})"
            )
            mismatches = self.query_all(sql_mismatch)

        return {
            "source_only_count": len(source_only),
            "target_only_count": len(target_only),
            "value_mismatch_count": len(mismatches),
            "source_only": source_only[:100],
            "target_only": target_only[:100],
            "value_mismatches": mismatches[:100],
            "pass": (len(source_only) == 0 and len(target_only) == 0
                     and len(mismatches) == 0)
        }
