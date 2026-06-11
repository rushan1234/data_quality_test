# -*- coding: utf-8 -*-
"""
Core data quality validation engine.
Provides reusable validation functions for the six data quality dimensions:
  accuracy, completeness, consistency, timeliness, uniqueness, compliance.
"""
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple


class ValidationResult:
    """Container for a single validation result."""

    def __init__(self, dimension: str, rule_name: str, passed: bool,
                 actual=None, expected=None, message: str = ""):
        self.dimension = dimension
        self.rule_name = rule_name
        self.passed = passed
        self.actual = actual
        self.expected = expected
        self.message = message
        self.timestamp = datetime.now().isoformat()

    def to_dict(self):
        return {
            "dimension": self.dimension,
            "rule_name": self.rule_name,
            "passed": self.passed,
            "actual": self.actual,
            "expected": self.expected,
            "message": self.message,
            "timestamp": self.timestamp,
        }

    def __repr__(self):
        status = "PASS" if self.passed else "FAIL"
        return f"[{status}] {self.dimension}/{self.rule_name}: {self.message}"


class DataValidator:
    """
    Data quality validation engine.

    Usage:
        validator = DataValidator()
        result = validator.check_completeness(total=1000, null_count=0, table="my_table", column="id")
        assert result.passed
    """

    def __init__(self):
        self.results: List[ValidationResult] = []

    def _record(self, result: ValidationResult):
        self.results.append(result)
        return result

    # ================================================================
    # 1. Completeness - 完整性
    # ================================================================
    def check_completeness(self, total, null_count, table="", column="",
                           tolerance=0.0):
        """Check that null/missing values are within tolerance."""
        if total == 0:
            return self._record(ValidationResult(
                "completeness", "null_check", False,
                actual=0, expected="total > 0",
                message=f"Table {table} has 0 rows"
            ))
        null_rate = null_count / total
        passed = null_rate <= tolerance
        return self._record(ValidationResult(
            "completeness", "null_check", passed,
            actual=f"{null_rate:.4%}", expected=f"<={tolerance:.4%}",
            message=f"{table}.{column}: null_rate={null_rate:.4%}, "
                    f"null_count={null_count}/{total}"
        ))

    def check_row_count(self, actual_count, expected_min=0, expected_max=None,
                        table=""):
        """Check that row count meets expectations."""
        expected_max = expected_max or float("inf")
        passed = expected_min <= actual_count <= expected_max
        return self._record(ValidationResult(
            "completeness", "row_count", passed,
            actual=actual_count,
            expected=f"[{expected_min}, {expected_max}]",
            message=f"{table}: row_count={actual_count}"
        ))

    def check_required_columns(self, row: Dict, required_columns: List[str],
                               table=""):
        """Check that all required columns have non-null values in a row."""
        missing = [col for col in required_columns
                   if row.get(col) is None or row.get(col) == ""]
        passed = len(missing) == 0
        return self._record(ValidationResult(
            "completeness", "required_columns", passed,
            actual=missing, expected=[],
            message=f"{table}: missing required columns: {missing}"
        ))

    # ================================================================
    # 2. Accuracy - 准确性
    # ================================================================
    def check_value_range(self, value, min_val=None, max_val=None,
                          table="", column=""):
        """Check that a value falls within an expected range."""
        passed = True
        if min_val is not None and value < min_val:
            passed = False
        if max_val is not None and value > max_val:
            passed = False
        return self._record(ValidationResult(
            "accuracy", "value_range", passed,
            actual=value, expected=f"[{min_val}, {max_val}]",
            message=f"{table}.{column}: value={value}"
        ))

    def check_exact_match(self, actual, expected, table="", column=""):
        """Check that actual value exactly matches expected."""
        passed = actual == expected
        return self._record(ValidationResult(
            "accuracy", "exact_match", passed,
            actual=actual, expected=expected,
            message=f"{table}.{column}: actual={actual} vs expected={expected}"
        ))

    def check_aggregate_match(self, source_val, target_val, tolerance=0.0,
                              table_source="", table_target="", column="",
                              func="SUM"):
        """Check that aggregate values match between source and target."""
        if source_val is None or target_val is None:
            return self._record(ValidationResult(
                "accuracy", "aggregate_match", False,
                actual=source_val, expected=target_val,
                message=f"{func}({column}): source={source_val}, "
                        f"target={target_val} (null encountered)"
            ))
        diff = abs(source_val - target_val)
        max_diff = abs(source_val) * tolerance if source_val != 0 else 0
        passed = diff <= max_diff
        return self._record(ValidationResult(
            "accuracy", "aggregate_match", passed,
            actual=source_val, expected=target_val,
            message=f"{func}({column}): source={source_val}, "
                    f"target={target_val}, diff={diff}, "
                    f"tolerance={tolerance:.4%}"
        ))

    def check_regex(self, value, pattern, table="", column=""):
        """Check that a value matches a regex pattern."""
        if value is None:
            passed = False
        else:
            passed = re.match(pattern, str(value)) is not None
        return self._record(ValidationResult(
            "accuracy", "regex_match", passed,
            actual=value, expected=pattern,
            message=f"{table}.{column}: value={value}, pattern={pattern}"
        ))

    # ================================================================
    # 3. Consistency - 一致性
    # ================================================================
    def check_cross_table_count(self, source_count, target_count,
                                source_table="", target_table=""):
        """Check that row counts match between source and target."""
        passed = source_count == target_count
        return self._record(ValidationResult(
            "consistency", "cross_table_count", passed,
            actual=source_count, expected=target_count,
            message=f"{source_table}({source_count}) vs "
                    f"{target_table}({target_count})"
        ))

    def check_cross_table_aggregate(self, source_val, target_val, column="",
                                    func="SUM", source_table="",
                                    target_table=""):
        """Check that aggregate values match between source and target."""
        passed = source_val == target_val
        return self._record(ValidationResult(
            "consistency", "cross_table_aggregate", passed,
            actual=source_val, expected=target_val,
            message=f"{func}({column}): {source_table}={source_val} vs "
                    f"{target_table}={target_val}"
        ))

    def check_referential_integrity(self, orphan_count, child_table="",
                                    parent_table="", join_key=""):
        """Check that no orphan records exist in child table."""
        passed = orphan_count == 0
        return self._record(ValidationResult(
            "consistency", "referential_integrity", passed,
            actual=orphan_count, expected=0,
            message=f"{child_table}.{join_key}: {orphan_count} orphan "
                    f"records not in {parent_table}"
        ))

    # ================================================================
    # 4. Timeliness - 及时性
    # ================================================================
    def check_data_freshness(self, latest_time: datetime,
                             max_delay_hours: int, table=""):
        """Check that data is updated within the SLA."""
        now = datetime.now()
        delay = (now - latest_time).total_seconds() / 3600
        passed = delay <= max_delay_hours
        return self._record(ValidationResult(
            "timeliness", "data_freshness", passed,
            actual=f"{delay:.2f}h", expected=f"<={max_delay_hours}h",
            message=f"{table}: latest={latest_time}, "
                    f"delay={delay:.2f}h, SLA={max_delay_hours}h"
        ))

    def check_etl_completion(self, is_completed: bool, table="",
                             partition=""):
        """Check that ETL has completed for a given partition."""
        return self._record(ValidationResult(
            "timeliness", "etl_completion", is_completed,
            actual=is_completed, expected=True,
            message=f"{table} partition={partition}: "
                    f"ETL completed={is_completed}"
        ))

    # ================================================================
    # 5. Uniqueness - 唯一性
    # ================================================================
    def check_unique(self, total_count, distinct_count, table="", column=""):
        """Check that a column has unique values."""
        duplicate_count = total_count - distinct_count
        passed = duplicate_count == 0
        return self._record(ValidationResult(
            "uniqueness", "unique_check", passed,
            actual=f"duplicates={duplicate_count}", expected="duplicates=0",
            message=f"{table}.{column}: total={total_count}, "
                    f"distinct={distinct_count}, "
                    f"duplicates={duplicate_count}"
        ))

    def check_primary_key(self, duplicate_count, table="", pk_column=""):
        """Check that primary key has no duplicates."""
        passed = duplicate_count == 0
        return self._record(ValidationResult(
            "uniqueness", "primary_key", passed,
            actual=duplicate_count, expected=0,
            message=f"{table}.{pk_column}: "
                    f"duplicate_count={duplicate_count}"
        ))

    # ================================================================
    # 6. Compliance - 合规性
    # ================================================================
    def check_pii_masking(self, value, masked=True, table="", column=""):
        """Check that PII data is properly masked."""
        passed = masked
        return self._record(ValidationResult(
            "compliance", "pii_masking", passed,
            actual="masked" if masked else "unmasked",
            expected="masked",
            message=f"{table}.{column}: "
                    f"PII data masking={'OK' if masked else 'FAILED'}"
        ))

    def check_sensitive_data(self, leak_count, table="", column=""):
        """Check that no sensitive data is leaked."""
        passed = leak_count == 0
        return self._record(ValidationResult(
            "compliance", "sensitive_data", passed,
            actual=leak_count, expected=0,
            message=f"{table}.{column}: {leak_count} sensitive data leaks"
        ))

    # ================================================================
    # Summary
    # ================================================================
    def summary(self) -> Dict:
        """Return a summary of all validation results."""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        failed = total - passed
        by_dimension = {}
        for r in self.results:
            by_dimension.setdefault(r.dimension, {"pass": 0, "fail": 0})
            if r.passed:
                by_dimension[r.dimension]["pass"] += 1
            else:
                by_dimension[r.dimension]["fail"] += 1
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": f"{passed/total:.2%}" if total else "N/A",
            "by_dimension": by_dimension,
            "failed_rules": [r.to_dict() for r in self.results if not r.passed]
        }

    def get_failures(self) -> List[ValidationResult]:
        """Return all failed validation results."""
        return [r for r in self.results if not r.passed]

    def reset(self):
        """Clear all results."""
        self.results.clear()
