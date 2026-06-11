#!/bin/bash
# ============================================================
# 一键执行所有数据质量测试
# Usage: bash start_test_all.sh [--target-table=<table>] [--target-db=<db>] [--html]
# ============================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

REPORT_DIR="./report"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_DIR="./logs"

mkdir -p "$REPORT_DIR" "$LOG_DIR"

echo "=========================================="
echo "  Data Quality Test Framework"
echo "  Start time: $(date)"
echo "=========================================="
echo ""

# Parse extra args
EXTRA_ARGS="$@"

# Default args
PYTEST_ARGS="cases/ -v --tb=short --report-dir=${REPORT_DIR}"

# Check if pytest is available
if ! command -v pytest &> /dev/null; then
    echo "ERROR: pytest not found. Please install pytest first."
    exit 1
fi

# Check configuration
if [ ! -f "lib/conf.cfg" ]; then
    echo "WARNING: lib/conf.cfg not found. Using default configuration."
    echo "  Please edit lib/conf.cfg to configure database connections."
fi

# Run all tests
echo "Running all data quality tests..."
echo "Command: pytest ${PYTEST_ARGS} ${EXTRA_ARGS}"
echo ""

pytest ${PYTEST_ARGS} ${EXTRA_ARGS} 2>&1 | tee "${LOG_DIR}/test_all_${TIMESTAMP}.log"

EXIT_CODE=${PIPESTATUS[0]}

echo ""
echo "=========================================="
echo "  Test completed at: $(date)"
echo "  Exit code: ${EXIT_CODE}"
echo "  Report dir: ${REPORT_DIR}"
echo "  Log file: ${LOG_DIR}/test_all_${TIMESTAMP}.log"
echo "=========================================="

# Generate summary if reports exist
if command -v python &> /dev/null && [ -f "tools/report/generate_summary.py" ]; then
    echo ""
    echo "Summary:"
    python tools/report/generate_summary.py --report-dir "${REPORT_DIR}" --format table
fi

exit ${EXIT_CODE}
