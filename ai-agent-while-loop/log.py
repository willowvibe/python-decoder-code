import json
from datetime import datetime
from pathlib import Path

RUNS = Path(__file__).parent / "runs"
_file = None
_totals = {"input": 0, "cache_read": 0, "output": 0}


def start_run():
    global _file
    RUNS.mkdir(exist_ok=True)
    path = RUNS / f"{datetime.now():%Y%m%d-%H%M%S}.jsonl"
    _file = open(path, "w")
    print(f"log: {path}")


def log_call(turn, response, results):
    usage = response.usage
    entry_usage = {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
    }
    if getattr(usage, "cache_read_input_tokens", None) is not None:
        entry_usage["cache_read_input_tokens"] = usage.cache_read_input_tokens
    by_id = {r["tool_use_id"]: r["content"] for r in results}
    _file.write(json.dumps({
        "turn": turn,
        "stop_reason": response.stop_reason,
        "usage": entry_usage,
        "tool_calls": [
            {"name": b.name, "input": b.input, "result": by_id.get(b.id, "")[:500]}
            for b in response.content if b.type == "tool_use"
        ],
    }) + "\n")
    _file.flush()
    _totals["input"] += usage.input_tokens
    _totals["cache_read"] += getattr(usage, "cache_read_input_tokens", 0) or 0
    _totals["output"] += usage.output_tokens


def print_summary(turns):
    _file.close()
    cost = (_totals["input"] / 1e6 * 1.40
            + _totals["cache_read"] / 1e6 * 0.26
            + _totals["output"] / 1e6 * 4.40)
    print(f"{turns} turns, {_totals['input']:,} input tokens, "
          f"{_totals['cache_read']:,} cached input tokens, "
          f"{_totals['output']:,} output tokens, ${cost:.4f} "
          "cost at Ollama glm-5.4 list prices")
