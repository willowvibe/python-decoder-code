# /// script
# requires-python = ">=3.11"
# dependencies = ["anthropic"]
# ///

import sys
from pathlib import Path
import anthropic
sys.path.append(str(Path(__file__).resolve().parents[1]))
from log import log_call, print_summary, start_run

question = " ".join(sys.argv[1:])
client = anthropic.Anthropic(base_url="http://localhost:11434", api_key="ollama")
start_run()
response = client.messages.create(
    model="glm-5.4:cloud", max_tokens=16000, messages=[{"role": "user", "content": question}]
)
for b in response.content:
    if b.type == "text": print(b.text)
log_call(1, response, [])
print_summary(1)
