#!/bin/bash
# ============================================================
# 每日数据质量巡检脚本
# 可在 crontab 中配置定时执行
# Usage: bash tools/shell/daily_check.sh
# ============================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
REPORT_DIR="${PROJECT_ROOT}/report/daily"
LOG_DIR="${PROJECT_ROOT}/logs"

mkdir -p "$REPORT_DIR" "$LOG_DIR"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG_FILE="${LOG_DIR}/daily_check_${TIMESTAMP}.log"

echo "========== Daily Data Quality Check: $(date) ==========" | tee -a "$LOG_FILE"

# Run all tests with JSON report
pytest "${PROJECT_ROOT}/cases/" \
    -v \
    --tb=short \
    --report-dir="${REPORT_DIR}" \
    2>&1 | tee -a "$LOG_FILE"

EXIT_CODE=${PIPESTATUS[0]}

echo "========== Check completed at $(date), exit code: ${EXIT_CODE} ==========" | tee -a "$LOG_FILE"

# Keep only last 30 days of reports
find "${REPORT_DIR}" -name "dq_report_*.json" -mtime +30 -delete 2>/dev/null || true
find "${LOG_DIR}" -name "daily_check_*.log" -mtime +30 -delete 2>/dev/null || true

exit ${EXIT_CODE}
