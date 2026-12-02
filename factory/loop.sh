#!/usr/bin/env bash
# Builder loop (Ralph loop). Each run starts a fresh Claude Code context on PROMPT.md.
# Usage: factory/loop.sh [max_runs] [max_budget_usd_per_run]
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.dotnet:$PATH"

MAX_RUNS="${1:-5}"
BUDGET="${2:-2}"
mkdir -p factory/logs

for i in $(seq 1 "$MAX_RUNS"); do
  stamp=$(date +%Y%m%d-%H%M%S)
  echo "=== run $i of $MAX_RUNS ($stamp)"
  claude -p "$(cat PROMPT.md)" \
    --max-budget-usd "$BUDGET" \
    --permission-mode acceptEdits \
    --allowedTools "Bash(dotnet:*),Bash(git:*),Bash(python3:*),Bash(ls:*),Bash(cat:*),Read,Edit,Write,Glob,Grep" \
    --output-format text < /dev/null 2>&1 | tee "factory/logs/run-$stamp.log"
  last=$(tail -n 5 "factory/logs/run-$stamp.log")
  if grep -q "ALL TASKS DONE" <<<"$last"; then echo "All tasks done."; break; fi
  if grep -q "BLOCKED" <<<"$last"; then echo "Blocked. Read the log, fix the spec or PLAN.md, run again."; break; fi
  factory/review.sh || { echo "Reviewer rejected the last commit. Stopping."; break; }
done
