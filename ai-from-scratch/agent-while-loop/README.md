# An AI agent is just a while loop

A plain-Python agent in 100 lines (`agent.py`): one `while` loop, two tools, no framework.
`log.py` is a small extra file that logs each call and adds up the cost.

## Run it

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com), signed in (`ollama signin`), because
`glm-5.4:cloud` runs on Ollama's cloud and uses your Ollama credits. No API key goes in the code.

```sh
git clone https://github.com/willowvibe/python-decoder-code
cd python-decoder-code/ai-from-scratch/agent-while-loop
uv run agent.py "What was UPI's highest month by transaction volume?"
```

To use another model, change `MODEL` in `agent.py` to one that supports tool calling.

## Build it up, as in the video

```sh
uv run steps/step1_chat.py "What was UPI's highest month by transaction volume?"      # one call: a chatbot, it guesses
uv run steps/step2_one_tool.py "What was UPI's highest month by transaction volume?"  # the model asks for a tool
uv run agent.py "What was UPI's highest month by transaction volume?"                 # the loop runs it
MAX_TURNS=1 uv run agent.py "For every year from 2017 to 2026, find the peak month by volume. Run one separate query per year."
```

Models vary between runs, so you may see a different number of queries than in the video.

## How it works

1. Send the messages and the tool descriptions to the model.
2. If `stop_reason` is `tool_use`, run each function it asked for and send every result back in one message.
   Errors go back too, marked `is_error`, so the model can fix its own query.
3. Repeat until `end_turn`, or until `MAX_TURNS` (default 8).

The tools:

- `run_sql`: one `SELECT`/`WITH` query on an in-memory DuckDB copy of the data, with file access switched off.
- `fetch_url`: the first 4,000 characters of text from an http/https page. It will open any address the model asks
  for, including ones on your own network, and a page can contain text written to trick the model. Fine for a demo
  on your machine; restrict it to sites you trust before using it for anything real.

Each run writes a log to `runs/`. The printed cost uses Ollama's GLM-5.4 list prices from 22 December 2026
($1.40 input, $0.26 cached input, $4.40 output per million tokens). For another model, change them in `log.py`.

## Tests

No model calls:

```sh
uv run --with duckdb --with pytest --with anthropic pytest -q test_tools.py
```

## Data

`data/upi_monthly.csv`: UPI monthly totals, April 2016 to November 2026 (128 months), from
[NPCI's UPI product statistics](https://www.npci.org.in/what-we-do/upi/product-statistics).
Columns: `month`, `banks`, `volume_mn` (transactions in millions), `value_cr` (value in crore rupees).
