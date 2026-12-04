#!/usr/bin/env bash
# Builder loop (Ralph loop) that follows the team box rules:
# work in a worktree on branch factory-run, never on main, commit as the teammate running it,
# then push the branch and open a pull request for a teammate to review and merge.
#
# Usage:  FACTORY_AUTHOR=<github-username or "Name <email>"> factory/loop.sh [max_runs] [max_usd_per_run]
# Example: FACTORY_AUTHOR=bdaher93 factory/loop.sh 3 2
set -uo pipefail
export PATH="$HOME/.dotnet:$PATH"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
MAX_RUNS="${1:-3}"
BUDGET="${2:-2}"
BRANCH="factory-run"
WT="$REPO/.claude/worktrees/$BRANCH"
SOLUTION="compiler/K2Generator.sln"   # the one test command: dotnet test compiler/K2Generator.sln

# 1. Who is running the loop. A GitHub username is looked up in the team list in ~/.claude/CLAUDE.md.
if [ -z "${FACTORY_AUTHOR:-}" ]; then
  echo "Set FACTORY_AUTHOR to your GitHub username or to \"Name <email>\". Team list:"
  grep -- '--author' "$HOME/.claude/CLAUDE.md" | grep -v '^When'
  exit 1
fi
if [[ "$FACTORY_AUTHOR" == *"<"* ]]; then
  AUTHOR="$FACTORY_AUTHOR"
else
  AUTHOR=$(grep "(\`$FACTORY_AUTHOR\`)" "$HOME/.claude/CLAUDE.md" | sed -n 's/.*--author "\(.*\)".*/\1/p')
  [ -n "$AUTHOR" ] || { echo "$FACTORY_AUTHOR is not in the team list in ~/.claude/CLAUDE.md. Log in once with: ssh teams@2.29.158.221"; exit 1; }
fi
echo "Commits will be authored by: $AUTHOR"

# 2. Worktree on the factory-run branch, rebased on the latest main.
git -C "$REPO" fetch -q origin
if [ ! -d "$WT" ]; then
  if git -C "$REPO" show-ref -q --verify "refs/heads/$BRANCH"; then
    git -C "$REPO" worktree add -q "$WT" "$BRANCH"
  else
    git -C "$REPO" worktree add -q "$WT" -b "$BRANCH" origin/main
  fi
fi
cd "$WT"
if [ -n "$(git status --porcelain)" ]; then
  echo "The worktree $WT has uncommitted changes. Commit or discard them, then run again."; exit 1
fi
git rebase -q origin/main || { echo "Rebase on main failed. Resolve it in $WT."; exit 1; }
mkdir -p factory/logs

RULES="Context for this run: you are in the git worktree $WT on branch $BRANCH. You work for $AUTHOR. Commit with --author \"$AUTHOR\" and keep your Co-Authored-By line. Do not push, do not open a pull request and do not merge: factory/loop.sh does that after the run. This overrides the general instruction to open a pull request per task."

publish() {
  if [ "$(git rev-list --count origin/main..HEAD)" -gt 0 ]; then
    git push -q -u origin "$BRANCH" 2>&1 | grep -v '^remote:' || true
    url=$(gh pr view "$BRANCH" --json url,state -q 'select(.state=="OPEN") | .url' 2>/dev/null)
    [ -n "$url" ] || url=$(gh pr create --fill --head "$BRANCH" 2>/dev/null | tail -1)
    echo "Pull request: $url (a teammate reviews and merges it on GitHub)"
  fi
}

for i in $(seq 1 "$MAX_RUNS"); do
  stamp=$(date +%Y%m%d-%H%M%S)
  before=$(git rev-parse HEAD)
  echo "=== run $i of $MAX_RUNS ($stamp)"
  claude -p "$(cat PROMPT.md)

$RULES" \
    --max-budget-usd "$BUDGET" \
    --permission-mode acceptEdits \
    --allowedTools "Bash(dotnet:*),Bash(git:*),Bash(python3:*),Bash(ls:*),Bash(cat:*),Read,Edit,Write,Glob,Grep" \
    --output-format text < /dev/null 2>&1 | tee "factory/logs/run-$stamp.log"

  if grep -q "ALL TASKS DONE" "factory/logs/run-$stamp.log"; then echo "All tasks done."; break; fi
  if grep -q "BLOCKED" "factory/logs/run-$stamp.log"; then echo "Blocked. Read factory/logs/run-$stamp.log, fix the spec or PLAN.md, run again."; break; fi
  if [ "$(git rev-parse HEAD)" = "$before" ]; then echo "No commit in this run. Read factory/logs/run-$stamp.log."; break; fi
  if [ -n "$(git status --porcelain)" ]; then echo "The run left uncommitted changes. Read the log."; break; fi

  # Gate: the factory runs the tests itself, so the result does not depend on an agent's permissions.
  gate="factory/logs/gate-$stamp.log"
  if [ -f "$SOLUTION" ]; then
    if dotnet test "$SOLUTION" > "$gate" 2>&1; then echo "Gate passed: dotnet test $SOLUTION"
    else echo "Gate failed: dotnet test $SOLUTION. Read $gate."; tail -n 20 "$gate"; break; fi
  else
    echo "No $SOLUTION yet, test gate skipped." > "$gate"
  fi

  "$REPO/factory/review.sh" "$WT" "$gate" || { echo "Reviewer rejected $(git log --oneline -1). Read factory/logs/review-*.log, then git revert HEAD if it is right."; break; }
done

publish
