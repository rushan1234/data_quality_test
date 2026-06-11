# -*- coding: utf-8 -*-
"""
及时性 (Timeliness) 示例测试用例。
验证数据产出是否在 SLA 规定时间内。
"""
import pytest
from datetime import datetime, timedelta
from lib.base_test import BaseDataQualityTest


@pytest.mark.timeliness
class TestTimeliness(BaseDataQualityTest):
    """及时性校验示例"""

    TARGET_TABLE = "example_ads_table"
    TARGET_DB = "analytics"

    def test_data_freshness_within_sla(self):
        """验证数据最新时间在 SLA 延迟范围内"""
        latest_time = datetime.now() - timedelta(hours=2)
        result = self.validator.check_data_freshness(
            latest_time, max_delay_hours=4, table=self.TARGET_TABLE
        )
        assert result.passed, result.message

    def test_data_freshness_exceeded_sla(self):
        """验证数据延迟超过 SLA 时能检测到"""
        latest_time = datetime.now() - timedelta(hours=5)
        result = self.validator.check_data_freshness(
            latest_time, max_delay_hours=4, table=self.TARGET_TABLE
        )
        assert not result.passed

    def test_etl_completion(self):
        """验证 ETL 任务已完成"""
        result = self.validator.check_etl_completion(
            True, table=self.TARGET_TABLE, partition="dt=2024-01-01"
        )
        assert result.passed, result.message
