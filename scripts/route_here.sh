#!/usr/bin/env bash
# route_here.sh — print a route card on demand, for sessions with no hooks.
#
# claude.ai cloud sessions (claude.ai/code, project threads) clone this repo but
# never load its hooks, so nothing routes a prompt automatically. Run this
# yourself with the task text before starting non-trivial work:
#
#   bash scripts/route_here.sh "make an instagram post for our bbq promo"
#
# It rebuilds the catalog and index when they are missing or older than an hour
# (both live in ~/.claude and are lost with the container), then prints the
# card, or nothing when no installed skill clearly fits. Read-only: no pending
# state, no IRON RULE, no learning log (that only happens in hook mode).
set -u
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
prompt="${*:-}"
if [ -z "$prompt" ]; then
  echo "usage: route_here.sh \"<task text>\"" >&2
  exit 2
fi
idx="$HOME/.claude/skill_index.json"
if [ ! -f "$idx" ] || [ -n "$(find "$idx" -mmin +60 2>/dev/null)" ]; then
  python3 "$here/build_catalog.py" --quiet >/dev/null 2>&1
  python3 "$here/build_index.py" --quiet >/dev/null 2>&1
fi
out="$(cd /tmp && CLAUDE_USER_INPUT="$prompt" python3 "$here/router.py" 2>/dev/null)"
if [ -n "$out" ]; then
  printf '%s\n' "$out"
else
  echo "[skill-router] no clear route: pick a skill yourself or skip one."
fi
