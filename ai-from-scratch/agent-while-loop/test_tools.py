# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb", "pytest", "anthropic"]
# ///

import pytest

import agent


def test_run_sql_latest_month():
    out = agent.run_sql("SELECT month, banks, volume_mn, value_cr FROM upi ORDER BY month DESC LIMIT 1")
    assert "2026-11" in out
    assert "762" in out
    assert "24715.0" in out
    assert "3112916.56" in out


def test_run_sql_128_months():
    out = agent.run_sql("SELECT COUNT(*) AS n FROM upi")
    assert "128" in out


@pytest.mark.parametrize("sql", ["DROP TABLE upi", "INSERT INTO upi VALUES ('x', 1, 1, 1)"])
def test_run_sql_rejects_writes(sql):
    with pytest.raises(ValueError):
        agent.run_sql(sql)


def test_run_sql_blocks_file_reads():
    with pytest.raises(Exception):
        agent.run_sql("SELECT * FROM read_text('/etc/hostname')")


def test_run_sql_rejects_multiple_statements():
    with pytest.raises(ValueError):
        agent.run_sql("SELECT 1; DROP TABLE upi")


def test_run_sql_allows_trailing_semicolon():
    out = agent.run_sql("SELECT COUNT(*) AS n FROM upi;")
    assert "128" in out


def test_run_sql_bad_column_raises():
    with pytest.raises(Exception) as exc:
        agent.run_sql("SELECT nope FROM upi")
    assert "nope" in str(exc.value)


def test_fetch_url_rejects_file():
    with pytest.raises(ValueError):
        agent.fetch_url("file:///etc/passwd")


def test_strip_html():
    page = (
        "<html><head><style>body{color:red}</style>"
        "<script>alert('x')</script></head>"
        "<body><h1>Hello</h1> <p>UPI&nbsp;grew<br>fast.</p></body></html>"
    )
    assert agent.strip_html(page) == "Hello UPI grew fast."
