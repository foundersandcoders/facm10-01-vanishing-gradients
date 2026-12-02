#!/usr/bin/env bash
# Reviewer: a second agent with a fresh context checks the last commit against the specification.
# Exit 0 = accepted, 1 = rejected (the commit is kept for a person to read).
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.dotnet:$PATH"
stamp=$(date +%Y%m%d-%H%M%S)

verdict=$(claude -p "You are the reviewer of the K2 Generator factory. Read CLAUDE.md and spec/SPEC.md. Then read the last commit with 'git show HEAD'. Reject it if it edits or deletes an existing test, hard-codes a scenario name or result, skips a rule of spec/SPEC.md that the task covers, or does more than one task. Run 'dotnet test' yourself. Answer with a short reason, then a final line that is exactly ACCEPT or REJECT." \
  --max-budget-usd 1 \
  --allowedTools "Bash(git:*),Bash(dotnet:*),Read,Glob,Grep" \
  --output-format text < /dev/null 2>&1 | tee "factory/logs/review-$stamp.log")

tail -n 1 <<<"$verdict" | grep -q "^ACCEPT" && exit 0 || exit 1
