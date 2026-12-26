#!/usr/bin/env bash
# ruff + mypy + pytest in one go. Always exits 0, so the output reaches Claude either way.
ok=1
uv run -q ruff check --output-format concise . || ok=0
uv run -q mypy --no-error-summary || ok=0
uv run -q pytest -q --no-header 2>&1 | tail -5; [ "${PIPESTATUS[0]}" = 0 ] || ok=0
[ "$ok" = 1 ] && echo "ALL CLEAN" || echo "NOT CLEAN"
exit 0
