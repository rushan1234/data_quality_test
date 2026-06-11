# -*- coding: utf-8 -*-
"""
Timeliness (及时性) 维度 conftest.
提供及时性相关的共享 fixtures。
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import pytest


@pytest.fixture(scope="module")
def timeliness_config():
    """及时性维度配置"""
    return {
        "max_delay_hours": 4,
    }
