# -*- coding: utf-8 -*-
"""
Root conftest.py for data quality test framework.
Provides shared fixtures for database connections, validators, and reporting.
"""
import os
import sys
import json
import pytest
from datetime import datetime

# Ensure lib/ is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))

from mysqlHelper import MySQLHelper
from redisHelper import RedisHelper
from data_validator import DataValidator


# ============================================================
# Pytest options
# ============================================================
def pytest_addoption(parser):
    parser.addoption(
        "--target-table", action="store", default="",
        help="Target table to test"
    )
    parser.addoption(
        "--target-db", action="store", default="",
        help="Target database to test"
    )
    parser.addoption(
        "--max-delay-hours", action="store", type=int, default=4,
        help="Max allowed data delay in hours (SLA)"
    )
    parser.addoption(
        "--report-dir", action="store", default="./report",
        help="Directory to store test reports"
    )


# ============================================================
# Session-scoped fixtures
# ============================================================
@pytest.fixture(scope="session")
def mysql_helper():
    """Shared MySQL helper instance."""
    return MySQLHelper()


@pytest.fixture(scope="session")
def redis_helper():
    """Shared Redis helper instance."""
    return RedisHelper()


@pytest.fixture(scope="session")
def validator():
    """Shared DataValidator instance for the session."""
    return DataValidator()


@pytest.fixture(scope="session")
def target_table(request):
    """Target table name from CLI option."""
    return request.config.getoption("--target-table")


@pytest.fixture(scope="session")
def target_db(request):
    """Target database name from CLI option."""
    return request.config.getoption("--target-db")


@pytest.fixture(scope="session")
def max_delay_hours(request):
    """Max allowed data delay from CLI option."""
    return request.config.getoption("--max-delay-hours")


@pytest.fixture(scope="session")
def report_dir(request):
    """Report output directory."""
    d = request.config.getoption("--report-dir")
    os.makedirs(d, exist_ok=True)
    return d


# ============================================================
# Test lifecycle hooks
# ============================================================
@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers", "accuracy: test data accuracy (准确性)"
    )
    config.addinivalue_line(
        "markers", "completeness: test data completeness (完整性)"
    )
    config.addinivalue_line(
        "markers", "consistency: test data consistency (一致性)"
    )
    config.addinivalue_line(
        "markers", "timeliness: test data timeliness (及时性)"
    )
    config.addinivalue_line(
        "markers", "uniqueness: test data uniqueness (唯一性)"
    )
    config.addinivalue_line(
        "markers", "compliance: test data compliance (合规性)"
    )
    config.addinivalue_line(
        "markers", "etl: test ETL pipeline quality"
    )
    config.addinivalue_line(
        "markers", "reconciliation: test end-to-end data reconciliation"
    )
    config.addinivalue_line(
        "markers", "realtime: test real-time data quality"
    )


def pytest_collection_modifyitems(session, config, items):
    """Add dimension marker info to test items."""
    for item in items:
        # Auto-add markers based on directory name
        for dim in ["accuracy", "completeness", "consistency",
                     "timeliness", "uniqueness", "compliance"]:
            if dim in item.nodeid:
                item.add_marker(pytest.mark.__getattr__(dim))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture test results and generate quality report data."""
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":
        result_data = {
            "test_id": item.nodeid,
            "outcome": report.outcome,
            "duration": report.duration,
            "timestamp": datetime.now().isoformat(),
            "markers": [m.name for m in item.iter_markers()],
        }
        if report.failed:
            result_data["failure_info"] = str(report.longrepr)

        # Store result in item for session-level collection
        if not hasattr(item.session, "_dq_results"):
            item.session._dq_results = []
        item.session._dq_results.append(result_data)


def pytest_sessionfinish(session, exitstatus):
    """Generate data quality report at session end."""
    if not hasattr(session, "_dq_results"):
        return

    results = session._dq_results
    report_dir = session.config.getoption("--report-dir", default="./report")
    os.makedirs(report_dir, exist_ok=True)

    report = {
        "report_time": datetime.now().isoformat(),
        "total": len(results),
        "passed": sum(1 for r in results if r["outcome"] == "passed"),
        "failed": sum(1 for r in results if r["outcome"] == "failed"),
        "results": results,
    }

    report_file = os.path.join(
        report_dir,
        f"dq_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\nData Quality Report saved to: {report_file}")
