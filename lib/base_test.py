# -*- coding: utf-8 -*-
"""
Base test class for data quality tests.
Provides common setup, teardown, and assertion helpers.
Follows the same TestCase pattern as a_systemTest.
"""
import sys
import os
import json
from datetime import datetime

# Ensure lib/ is importable
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))

from data_validator import DataValidator, ValidationResult
from mysqlHelper import MySQLHelper
from redisHelper import RedisHelper


class BaseDataQualityTest:
    """
    Base class for data quality test cases.

    Provides:
    - self.validator: DataValidator instance to accumulate results
    - self.mysql: MySQLHelper for database queries
    - self.redis: RedisHelper for cache queries
    - Assert helpers that integrate with the validator

    Usage in test cases:
        class TestCase(BaseDataQualityTest):
            def test_completeness(self):
                null_count = self.mysql.query_null_count("user_table", "user_id")
                total = self.mysql.query_count("user_table")
                result = self.validator.check_completeness(
                    total, null_count, table="user_table", column="user_id"
                )
                assert result.passed, result.message
    """

    # Subclasses can override to specify the target table/database
    TARGET_TABLE = ""
    TARGET_DB = ""

    @classmethod
    def setup_class(cls):
        """Class-level setup: initialize shared resources."""
        cls.validator = DataValidator()
        cls.mysql = MySQLHelper()
        cls.redis = RedisHelper()
        cls._test_start_time = datetime.now()

    @classmethod
    def teardown_class(cls):
        """Class-level teardown: output validation summary."""
        summary = cls.validator.summary()
        elapsed = (datetime.now() - cls._test_start_time).total_seconds()
        summary["elapsed_seconds"] = elapsed
        summary["table"] = cls.TARGET_TABLE
        summary["database"] = cls.TARGET_DB

        # Print summary for log collection
        print("\n" + "=" * 60)
        print(f"Data Quality Report: {cls.TARGET_TABLE}")
        print("=" * 60)
        print(f"Total checks: {summary['total']}")
        print(f"Passed: {summary['passed']}")
        print(f"Failed: {summary['failed']}")
        print(f"Pass rate: {summary['pass_rate']}")
        print(f"Elapsed: {elapsed:.2f}s")
        if summary["failed_rules"]:
            print("\nFailed rules:")
            for rule in summary["failed_rules"]:
                print(f"  - [{rule['dimension']}] {rule['rule_name']}: "
                      f"{rule['message']}")
        print("=" * 60)

    def setup_method(self):
        """Per-test setup (placeholder for custom logic)."""
        pass

    def teardown_method(self):
        """Per-test teardown (placeholder for custom logic)."""
        pass

    # ---- Convenience assertion helpers ----
    def assert_completeness(self, total, null_count, table="", column="",
                            tolerance=0.0):
        """Assert completeness and return result."""
        result = self.validator.check_completeness(
            total, null_count, table, column, tolerance
        )
        assert result.passed, result.message

    def assert_row_count(self, actual, expected_min=0, expected_max=None,
                         table=""):
        """Assert row count within range."""
        result = self.validator.check_row_count(
            actual, expected_min, expected_max, table
        )
        assert result.passed, result.message

    def assert_accuracy(self, actual, expected, table="", column=""):
        """Assert exact match."""
        result = self.validator.check_exact_match(
            actual, expected, table, column
        )
        assert result.passed, result.message

    def assert_aggregate_match(self, source_val, target_val, tolerance=0.0,
                               table_source="", table_target="", column="",
                               func="SUM"):
        """Assert aggregate values match within tolerance."""
        result = self.validator.check_aggregate_match(
            source_val, target_val, tolerance,
            table_source, table_target, column, func
        )
        assert result.passed, result.message

    def assert_consistency(self, source_count, target_count,
                           source_table="", target_table=""):
        """Assert cross-table count consistency."""
        result = self.validator.check_cross_table_count(
            source_count, target_count, source_table, target_table
        )
        assert result.passed, result.message

    def assert_uniqueness(self, total_count, distinct_count, table="",
                          column=""):
        """Assert column uniqueness."""
        result = self.validator.check_unique(
            total_count, distinct_count, table, column
        )
        assert result.passed, result.message

    def assert_timeliness(self, latest_time, max_delay_hours, table=""):
        """Assert data freshness within SLA."""
        result = self.validator.check_data_freshness(
            latest_time, max_delay_hours, table
        )
        assert result.passed, result.message

    def assert_no_pii_leak(self, value, masked=True, table="", column=""):
        """Assert PII data is properly masked."""
        result = self.validator.check_pii_masking(
            value, masked, table, column
        )
        assert result.passed, result.message
