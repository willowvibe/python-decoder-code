---
name: fix-types
description: Fix ruff and mypy errors at the cause, and prove every bug fix with a test.
disable-model-invocation: true
allowed-tools: Bash(bash ${CLAUDE_SKILL_DIR}/scripts/check.sh)
---

# Fix lint and types

Errors now:

!`bash ${CLAUDE_SKILL_DIR}/scripts/check.sh`

1. Fix the cause. Never add `# type: ignore`, `# noqa`, `Any` or `cast`.
2. When a type is wrong, believe the docstring, then the callers.
3. Before each fix that changes behaviour, add a test that fails without it.
4. Run the check again until it prints ALL CLEAN.
5. Finish with two lists: "types only" and "real bugs found".
