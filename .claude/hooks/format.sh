#!/usr/bin/env bash
# PostToolUse hook: format the file Claude just edited.
set -euo pipefail

file=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))')
[ -z "$file" ] || [ ! -f "$file" ] && exit 0

case "$file" in
  *.py)
    uv run --quiet ruff format "$file" >/dev/null
    uv run --quiet ruff check --fix --quiet "$file" >/dev/null || true
    ;;
  *.html)
    uv run --quiet djlint "$file" --reformat --quiet >/dev/null || true
    ;;
esac
exit 0
