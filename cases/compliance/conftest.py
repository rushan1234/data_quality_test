# -*- coding: utf-8 -*-
"""
Compliance (合规性) 维度 conftest.
提供合规性相关的共享 fixtures。
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "lib"))

import pytest


@pytest.fixture(scope="module")
def compliance_config():
    """合规性维度配置"""
    return {
        "pii_columns": ["phone", "email", "id_card", "name"],
        "sensitive_columns": ["password", "token", "secret"],
    }
