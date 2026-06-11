# -*- coding: utf-8 -*-
"""
唯一性 (Uniqueness) 示例测试用例。
验证主键/关键字段是否唯一。
"""
import pytest
from lib.base_test import BaseDataQualityTest


@pytest.mark.uniqueness
class TestUniqueness(BaseDataQualityTest):
    """唯一性校验示例"""

    TARGET_TABLE = "example_ads_table"
    TARGET_DB = "analytics"

    def test_user_id_unique(self):
        """验证 user_id 字段无重复值"""
        result = self.validator.check_unique(
            10000, 10000, self.TARGET_TABLE, "user_id"
        )
        assert result.passed, result.message

    def test_primary_key_no_duplicates(self):
        """验证主键无重复"""
        result = self.validator.check_primary_key(
            0, self.TARGET_TABLE, "id"
        )
        assert result.passed, result.message

    def test_duplicate_detection(self):
        """验证能检测到重复值"""
        result = self.validator.check_unique(
            10000, 9998, self.TARGET_TABLE, "order_id"
        )
        assert not result.passed
        assert "duplicates=2" in result.actual
