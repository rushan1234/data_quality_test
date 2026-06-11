# -*- coding: utf-8 -*-
"""
一致性 (Consistency) 示例测试用例。
验证跨表/跨系统数据是否一致。
"""
import pytest
from lib.base_test import BaseDataQualityTest


@pytest.mark.consistency
class TestConsistency(BaseDataQualityTest):
    """一致性校验示例"""

    TARGET_TABLE = "example_ads_table"
    TARGET_DB = "analytics"

    def test_cross_table_count(self):
        """验证源表和目标表行数一致"""
        result = self.validator.check_cross_table_count(
            10000, 10000, "source_ods_table", self.TARGET_TABLE
        )
        assert result.passed, result.message

    def test_cross_table_aggregate(self):
        """验证源表和目标表聚合值一致"""
        result = self.validator.check_cross_table_aggregate(
            500000.0, 500000.0, column="revenue", func="SUM",
            source_table="source_ods", target_table=self.TARGET_TABLE
        )
        assert result.passed, result.message

    def test_referential_integrity(self):
        """验证无孤立记录（外键完整性）"""
        result = self.validator.check_referential_integrity(
            0, child_table="order_detail", parent_table="order_header",
            join_key="order_id"
        )
        assert result.passed, result.message
