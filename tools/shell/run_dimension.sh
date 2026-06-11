#!/bin/bash
# ============================================================
# 按维度运行数据质量测试
# Usage: bash tools/shell/run_dimension.sh <dimension> [pytest extra args]
#   dimension: accuracy | completeness | consistency | timeliness | uniqueness | compliance | all
# ============================================================
set -e

DIMENSION="${1:-all}"
shift 2>/dev/null || true
EXTRA_ARGS="$@"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

cd "$PROJECT_ROOT"

case "$DIMENSION" in
    accuracy|completeness|consistency|timeliness|uniqueness|compliance)
        echo "Running ${DIMENSION} tests..."
        pytest "cases/${DIMENSION}/" -v -m "${DIMENSION}" --tb=short ${EXTRA_ARGS}
        ;;
    all)
        echo "Running all data quality tests..."
        pytest cases/ -v --tb=short ${EXTRA_ARGS}
        ;;
    *)
        echo "Usage: $0 <accuracy|completeness|consistency|timeliness|uniqueness|compliance|all> [pytest args]"
        exit 1
        ;;
esac
