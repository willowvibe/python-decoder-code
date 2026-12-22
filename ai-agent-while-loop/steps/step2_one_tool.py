# /// script
# requires-python = ">=3.11"
# dependencies = ["anthropic"]
# ///

import json, sys
from pathlib import Path
import anthropic
sys.path.append(str(Path(__file__).resolve().parents[1]))
from log import log_call, print_summary, start_run

RUN_SQL = {
    "name": "run_sql",
    "description": "Run one read-only DuckDB query over `upi` (month YYYY-MM, banks, "
    "volume_mn = transactions in millions, value_cr = value in crore rupees). Use SELECT/WITH.",
    "input_schema": {
        "type": "object", "properties": {"sql": {"type": "string"}},
        "required": ["sql"], "additionalProperties": False,
    },
    "strict": True,
}

question = " ".join(sys.argv[1:])
client = anthropic.Anthropic(base_url="http://localhost:11434", api_key="ollama")
start_run()
response = client.messages.create(
    model="glm-5.4:cloud", max_tokens=16000, tools=[RUN_SQL],
    messages=[{"role": "user", "content": question}],
)
print("stop_reason:", response.stop_reason)
for b in response.content:
    if b.type != "thinking":
        print(json.dumps(b.model_dump(), indent=2))
log_call(1, response, [])
print_summary(1)
