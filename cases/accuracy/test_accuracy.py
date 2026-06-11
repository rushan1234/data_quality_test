# -*- coding: utf-8 -*-
"""
准确性 (Accuracy) 示例测试用例。
验证数据值是否与真实情况一致。
"""
import pytest
from lib.base_test import BaseDataQualityTest


@pytest.mark.accuracy
class TestAccuracy(BaseDataQualityTest):
    """准确性校验示例"""

    TARGET_TABLE = "example_ads_table"
    TARGET_DB = "analytics"

    def test_value_range(self):
        """验证数值字段在合理范围内"""
        # 示例：检查 ctr 字段值在 [0, 1] 之间
        result = self.validator.check_value_range(0.05, 0, 1, self.TARGET_TABLE, "ctr")
        assert result.passed, result.message

    def test_aggregate_match(self):
        """验证聚合值匹配（源表 vs 目标表）"""
        # 示例：SUM(amount) 在源表和目标表中一致
        result = self.validator.check_aggregate_match(
            100000.0, 100000.0, tolerance=0.01,
            table_source="source_ods", table_target=self.TARGET_TABLE,
            column="amount", func="SUM"
        )
        assert result.passed, result.message

    def test_exact_match(self):
        """验证精确值匹配"""
        result = self.validator.check_exact_match(
            12345, 12345, self.TARGET_TABLE, "id"
        )
        assert result.passed, result.message

    def test_regex_pattern(self):
        """验证字段格式符合正则"""
        result = self.validator.check_regex(
            "2024-01-01", r"^\d{4}-\d{2}-\d{2}$", self.TARGET_TABLE, "date"
        )
        assert result.passed, result.message
