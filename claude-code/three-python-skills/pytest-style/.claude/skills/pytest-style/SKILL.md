---
name: pytest-style
description: How this team writes pytest tests. Use whenever tests are written or changed.
---

# Our pytest style

1. One parametrized table per behaviour, every row `pytest.param(..., id="plain words")`.
2. Name tests `test_<function>__<behaviour>`, with two underscores. No test classes.
3. Every `pytest.raises` has a `match=` on the message.
4. Shared setup goes in a fixture in `tests/conftest.py`. No mocks: use `tmp_path` for files.
5. Mark tests that touch files with `@pytest.mark.io`.
