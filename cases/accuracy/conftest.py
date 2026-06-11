# -*- coding: utf-8 -*-
"""
Accuracy (准确性) 维度 conftest.
提供准确性相关的共享 fixtures。
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import pytest
from config import config


@pytest.fixture(scope="module")
def accuracy_config():
    """准确性维度配置"""
    return {
        "tolerance": 0.05,  # 5% tolerance for aggregate comparisons
    }
