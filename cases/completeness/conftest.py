# -*- coding: utf-8 -*-
"""
Completeness (完整性) 维度 conftest.
提供完整性相关的共享 fixtures。
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import pytest


@pytest.fixture(scope="module")
def completeness_config():
    """完整性维度配置"""
    return {
        "null_tolerance": 0.0,  # 0% null tolerance by default
        "min_row_count": 1,
    }
