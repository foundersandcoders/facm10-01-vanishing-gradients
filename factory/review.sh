#!/usr/bin/env bash
# Reviewer: a second agent with a fresh context checks the last commit of the factory worktree.
# Usage: factory/review.sh <worktree>   Exit 0 = ACCEPT, 1 = REJECT.
set -uo pipefail
export PATH="$HOME/.dotnet:$PATH"
cd "${1:?worktree path}"
mkdir -p factory/logs
stamp=$(date +%Y%m%d-%H%M%S)

claude -p "You are the reviewer of the K2 Generator factory. Read CLAUDE.md and spec/SPEC.md. Then read the last commit with 'git show HEAD' (it is one builder task on branch $(git branch --show-current)). Reject it if it edits or deletes an existing test, hard-codes a scenario name or result, skips a rule of spec/SPEC.md that the task covers, or does more than one task. Run 'dotnet test' yourself. Do not change any file. Answer with a short reason, then a final line that is exactly ACCEPT or REJECT." \
  --max-budget-usd 1 \
  --allowedTools "Bash(git show:*),Bash(git log:*),Bash(git diff:*),Bash(dotnet:*),Read,Glob,Grep" \
  --output-format text < /dev/null 2>&1 | tee "factory/logs/review-$stamp.log"

tail -n 3 "factory/logs/review-$stamp.log" | grep -q "^ACCEPT" && exit 0 || exit 1
