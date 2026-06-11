# -*- coding: utf-8 -*-
"""
完整性 (Completeness) 示例测试用例。
验证数据是否缺失、空值率是否达标。
"""
import pytest
from lib.base_test import BaseDataQualityTest


@pytest.mark.completeness
class TestCompleteness(BaseDataQualityTest):
    """完整性校验示例"""

    TARGET_TABLE = "example_ads_table"
    TARGET_DB = "analytics"

    def test_required_columns_not_null(self):
        """验证必填字段无空值"""
        sample_row = {"user_id": "U001", "event_type": "click"}
        required = ["user_id", "event_type", "event_time"]
        result = self.validator.check_required_columns(
            sample_row, required, self.TARGET_TABLE
        )
        assert result.passed, result.message

    def test_null_rate_within_tolerance(self):
        """验证空值率在容忍范围内"""
        total = 10000
        null_count = 50
        expected_null_rate = 0.01  # 1% tolerance
        result = self.validator.check_completeness(
            total, null_count, self.TARGET_TABLE, "user_id",
            tolerance=expected_null_rate
        )
        assert result.passed, result.message

    def test_row_count_meets_minimum(self):
        """验证数据量不低于最低阈值"""
        result = self.validator.check_row_count(
            10000, expected_min=1000, table=self.TARGET_TABLE
        )
        assert result.passed, result.message

    def test_row_count_within_range(self):
        """验证数据量在预期范围内"""
        result = self.validator.check_row_count(
            10000, expected_min=5000, expected_max=20000, table=self.TARGET_TABLE
        )
        assert result.passed, result.message
