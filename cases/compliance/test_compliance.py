# -*- coding: utf-8 -*-
"""
合规性 (Compliance) 示例测试用例。
验证脱敏、敏感数据保护等合规要求。
"""
import pytest
from lib.base_test import BaseDataQualityTest


@pytest.mark.compliance
class TestCompliance(BaseDataQualityTest):
    """合规性校验示例"""

    TARGET_TABLE = "example_ads_table"
    TARGET_DB = "analytics"

    def test_pii_masking(self):
        """验证 PII 数据已被脱敏"""
        masked_phone = "138****1234"
        result = self.validator.check_pii_masking(
            masked_phone, masked=True, table=self.TARGET_TABLE, column="phone"
        )
        assert result.passed, result.message

    def test_pii_not_masked_detected(self):
        """验证检测到未脱敏的 PII 数据"""
        raw_phone = "13812341234"
        result = self.validator.check_pii_masking(
            raw_phone, masked=False, table=self.TARGET_TABLE, column="phone"
        )
        assert not result.passed

    def test_no_sensitive_data_leak(self):
        """验证无敏感数据泄露"""
        result = self.validator.check_sensitive_data(
            0, table=self.TARGET_TABLE, column="password"
        )
        assert result.passed, result.message
