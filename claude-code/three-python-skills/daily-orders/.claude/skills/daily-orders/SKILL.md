---
name: daily-orders
description: Load a day of shop orders and report revenue. Use for any question about daily orders, sales or revenue.
allowed-tools: Bash(uv run ${CLAUDE_SKILL_DIR}/scripts/load_day.py *)
---

# Daily orders

1. Run `uv run ${CLAUDE_SKILL_DIR}/scripts/load_day.py <YYYY-MM-DD>` from the project folder.
2. Report its numbers as printed. Don't recompute them or write your own query.
3. If it prints FAILED, stop. Say which check failed, and don't give a revenue number.
