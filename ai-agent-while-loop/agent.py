# /// script
# requires-python = ">=3.11"
# dependencies = ["anthropic", "duckdb"]
# ///

import html, json, os, re, sys, urllib.request
from pathlib import Path
import anthropic, duckdb
from log import log_call, print_summary, start_run

MAX_TURNS = int(os.getenv("MAX_TURNS", "8"))
MODEL = "glm-5.4:cloud"
DATA = Path(__file__).resolve().parent / "data/upi_monthly.csv"

con = duckdb.connect()
con.execute(f"CREATE TABLE upi AS SELECT * FROM read_csv_auto('{DATA}')")
con.execute("SET enable_external_access = false"); con.execute("SET lock_configuration = true")
SYSTEM = "Answer UPI questions using run_sql over `upi` (month, banks, volume_mn, value_cr) and fetch_url. Be brief."
TOOLS = [
    {
        "name": "run_sql",
        "description": "Run one read-only DuckDB query over `upi` (month YYYY-MM, banks, "
        "volume_mn = transactions in millions, value_cr = value in crore rupees). Use SELECT/WITH.",
        "input_schema": {
            "type": "object", "properties": {"sql": {"type": "string"}},
            "required": ["sql"], "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "fetch_url",
        "description": "Fetch an http/https page and return its visible text (first 4000 chars).",
        "input_schema": {
            "type": "object", "properties": {"url": {"type": "string"}},
            "required": ["url"], "additionalProperties": False,
        },
        "strict": True,
    },
]

def run_sql(sql):
    sql = sql.strip().removesuffix(";").strip()
    if ";" in sql: raise ValueError("Only one SQL statement is allowed")
    if not sql.upper().startswith(("SELECT", "WITH")): raise ValueError("Only SELECT and WITH queries are allowed")
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchmany(50)
    return "\n".join([" | ".join(cols)] + [" | ".join(map(str, r)) for r in rows])

def strip_html(page):
    page = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page))).strip()

def fetch_url(url):
    if not url.startswith(("http://", "https://")):
        raise ValueError("Only http and https URLs are allowed")
    req = urllib.request.Request(url, headers={"User-Agent": "python-decoder-demo"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        page = resp.read().decode(resp.headers.get_content_charset() or "utf-8", "replace")
    return strip_html(page)[:4000]

FUNCS = {"run_sql": run_sql, "fetch_url": fetch_url}

def main():
    question = " ".join(sys.argv[1:])
    if not question: sys.exit('usage: uv run agent.py "question"')
    # Ollama speaks the same messages API.
    client = anthropic.Anthropic(base_url="http://localhost:11434", api_key="ollama")
    messages = [{"role": "user", "content": question}]
    start_run()
    turn = 0
    while turn < MAX_TURNS:
        turn += 1
        response = client.messages.create(model=MODEL, max_tokens=16000, system=SYSTEM, tools=TOOLS, messages=messages)
        for b in response.content:
            if b.type == "text": print(b.text)
            elif b.type == "tool_use": print(f"[tool] {b.name} {json.dumps(b.input)}")
        results = []
        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            for b in [b for b in response.content if b.type == "tool_use"]:
                try:
                    out = str(FUNCS[b.name](**b.input))
                    item = {"type": "tool_result", "tool_use_id": b.id, "content": out}
                except Exception as e:
                    item = {"type": "tool_result", "tool_use_id": b.id, "content": str(e), "is_error": True}
                results.append(item)
            messages.append({"role": "user", "content": results})
        log_call(turn, response, results)
        if response.stop_reason == "end_turn":
            break
        if response.stop_reason == "refusal":
            print("Refused: the model declined this request.")
            break
    else:
        print("Stopped: hit the turn limit")
    print_summary(turn)

if __name__ == "__main__":
    main()
