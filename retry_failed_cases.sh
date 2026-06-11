#!/bin/bash
# ============================================================
# 重跑上次失败的测试用例
# Usage: bash retry_failed_cases.sh [--max-failures=N]
#
# 从 pytest 的 --lf (last failed) 功能重跑失败用例
# ============================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

MAX_FAILURES="${1:-10}"

echo "Retrying last failed test cases..."
echo "Max failures to retry: ${MAX_FAILURES}"

# Use pytest last-failed plugin
pytest cases/ \
    --lf \
    -v \
    --tb=short \
    --maxfail="${MAX_FAILURES}" \
    2>&1

EXIT_CODE=$?

echo ""
if [ ${EXIT_CODE} -eq 0 ]; then
    echo "All retried tests passed."
elif [ ${EXIT_CODE} -eq 1 ]; then
    echo "Some retried tests still failed. Check output above."
elif [ ${EXIT_CODE} -eq 5 ]; then
    echo "No failed tests to retry (all passed in previous run)."
fi

exit ${EXIT_CODE}
