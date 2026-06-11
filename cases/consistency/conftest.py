# -*- coding: utf-8 -*-
"""
Consistency (一致性) 维度 conftest.
提供一致性相关的共享 fixtures。
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import pytest


@pytest.fixture(scope="module")
def consistency_config():
    """一致性维度配置"""
    return {
        "cross_table_tolerance": 0.0,
    }
