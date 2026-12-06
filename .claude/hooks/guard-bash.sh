#!/usr/bin/env bash
# PreToolUse hook for Bash: block risky git commands and commits that fail lint.
# Exit code 2 blocks the command and shows the message to Claude.
set -uo pipefail

cmd=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input", {}).get("command", ""))')

block() {
  echo "Blocked by .claude/hooks/guard-bash.sh: $1" >&2
  exit 2
}

if [[ "$cmd" =~ git[[:space:]]+push.*([[:space:]]|:)(main|master)([[:space:]]|$) ]]; then
  block "do not push to main. Push your feature branch and open a PR."
fi

if [[ "$cmd" =~ git[[:space:]]+push.*(--force([[:space:]]|$)|[[:space:]]-f([[:space:]]|$)) ]]; then
  block "force push is not allowed. Use --force-with-lease on your own branch only if the user asks."
fi

if [[ "$cmd" =~ --no-verify ]]; then
  block "do not skip git hooks with --no-verify. Fix the failing check instead."
fi

env_read_re='(cat|less|more|head|tail|source)[[:space:]]+[^|;]*\.env([[:space:]]|$)'
if [[ "$cmd" =~ $env_read_re ]]; then
  block "do not read .env. Use .env.example for variable names."
fi

if [[ "$cmd" =~ git[[:space:]]+commit ]]; then
  cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
  if ! out=$(uv run --quiet ruff check 2>&1); then
    block "ruff check fails. Fix these before committing:
$out"
  fi
  if ! out=$(uv run --quiet ruff format --check 2>&1); then
    block "files are not formatted. Run 'uv run ruff format' first:
$out"
  fi
fi

exit 0
