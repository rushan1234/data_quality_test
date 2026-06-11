# -*- coding: utf-8 -*-
"""
Hive/Spark helper for data quality testing on data warehouse.
Supports querying Hive tables and running Spark SQL for batch data validation.
"""
import subprocess
import json
from typing import List, Dict, Optional


class HiveHelper:
    """Hive operations for data warehouse quality testing."""

    def __init__(self, host="127.0.0.1", port=10000, database="default"):
        self.host = host
        self.port = port
        self.database = database

    def execute(self, sql, database=None):
        """Execute Hive SQL via beeline and return results."""
        db = database or self.database
        cmd = (
            f"beeline -u 'jdbc:hive2://{self.host}:{self.port}/{db}' "
            f"-e \"{sql}\" --outputformat=json2"
        )
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"Hive query failed: {result.stderr}")
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            return result.stdout

    def query_one(self, sql, database=None):
        """Execute query and return one row."""
        result = self.execute(sql, database)
        if isinstance(result, dict) and "rows" in result:
            return result["rows"][0] if result["rows"] else None
        return result

    def query_all(self, sql, database=None):
        """Execute query and return all rows."""
        result = self.execute(sql, database)
        if isinstance(result, dict) and "rows" in result:
            return result["rows"]
        return result

    def query_count(self, table, where=None, database=None):
        """Get row count of a Hive table."""
        sql = f"SELECT COUNT(*) AS cnt FROM {table}"
        if where:
            sql += f" WHERE {where}"
        row = self.query_one(sql, database)
        return row["cnt"] if row else 0

    def query_null_count(self, table, column, database=None):
        """Count NULL values in a Hive table column."""
        sql = f"SELECT COUNT(*) AS cnt FROM {table} WHERE {column} IS NULL"
        row = self.query_one(sql, database)
        return row["cnt"] if row else 0

    def query_duplicate_count(self, table, column, database=None):
        """Count duplicate values in a Hive table column."""
        sql = (
            f"SELECT COUNT(*) AS cnt FROM ("
            f"  SELECT {column} FROM {table} "
            f"  GROUP BY {column} HAVING COUNT(*) > 1"
            f") t"
        )
        row = self.query_one(sql, database)
        return row["cnt"] if row else 0

    def get_partition_list(self, table, database=None):
        """Get list of partitions for a Hive table."""
        sql = f"SHOW PARTITIONS {table}"
        return self.query_all(sql, database)

    def get_latest_partition(self, table, database=None):
        """Get the latest partition name for a Hive table."""
        partitions = self.get_partition_list(table, database)
        if not partitions:
            return None
        return partitions[-1]

    def check_partition_exists(self, table, partition_spec, database=None):
        """Check if a specific partition exists."""
        sql = f"SHOW PARTITIONS {table} PARTITION({partition_spec})"
        result = self.query_all(sql, database)
        return len(result) > 0

    def compare_with_mysql(self, hive_table, mysql_helper, mysql_table,
                           column, func="COUNT", where=None,
                           hive_db=None, mysql_db=None, tolerance=0.0):
        """
        Compare aggregate values between Hive and MySQL tables.
        Useful for verifying ETL correctness.
        """
        hive_sql = f"SELECT {func}({column}) AS val FROM {hive_table}"
        if where:
            hive_sql += f" WHERE {where}"
        hive_val = self.query_one(hive_sql, hive_db)
        hive_val = hive_val["val"] if hive_val else None

        mysql_val = mysql_helper.query_aggregate(
            mysql_table, column, func.lower(), where, mysql_db
        )

        diff = abs((hive_val or 0) - (mysql_val or 0))
        max_diff = abs(hive_val or 0) * tolerance if hive_val else 0
        return {
            "hive_value": hive_val,
            "mysql_value": mysql_val,
            "diff": diff,
            "match": diff <= max_diff,
            "tolerance": tolerance
        }
