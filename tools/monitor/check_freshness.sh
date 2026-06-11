#!/bin/bash
# ============================================================
# 数据新鲜度监控脚本
# Usage: bash tools/monitor/check_freshness.sh [table_name]
# ============================================================
set -e

TABLE="${1:-example_ads_table}"
MAX_DELAY_HOURS="${2:-4}"

echo "Checking data freshness for table: ${TABLE}"
echo "Max allowed delay: ${MAX_DELAY_HOURS}h"

# Run only timeliness tests for the specified table
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

cd "$PROJECT_ROOT"
pytest "cases/timeliness/" -v -m timeliness --tb=line \
    --target-table="${TABLE}" --max-delay-hours="${MAX_DELAY_HOURS}"
