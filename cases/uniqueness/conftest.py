# -*- coding: utf-8 -*-
"""
Uniqueness (唯一性) 维度 conftest.
提供唯一性相关的共享 fixtures。
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import pytest


@pytest.fixture(scope="module")
def uniqueness_config():
    """唯一性维度配置"""
    return {
        "duplicate_tolerance": 0,
    }
