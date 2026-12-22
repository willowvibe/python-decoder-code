# Python Decoder: code from the videos

Code for the [Python Decoder](https://www.youtube.com/@pythondecoder101) YouTube channel.
More at [pythondecoder.com](https://pythondecoder.com).

## Examples

### AI from scratch

| Example | What it is |
|---|---|
| [`agent-while-loop`](ai-from-scratch/agent-while-loop) | An AI agent in 100 lines of plain Python: one `while` loop, two tools, no framework |

## How the folders work

Examples are grouped by topic, then one folder per video or Short:

| Topic folder | What goes in it |
|---|---|
| `ai-from-scratch/` | Agents, MCP servers, small models |
| `claude-code/` | Claude Code setup, skills, hooks |
| `data/` | DuckDB, Polars, pandas, real datasets |
| `python/` | Core Python, speed, uv, Ruff and other tools |

A topic folder appears with its first example. Each example runs on its own:

```text
<topic>/<example>/
  README.md      what it does, how to run it, where the data comes from
  <main>.py      the finished code from the video
  steps/         earlier versions, numbered in the order the video builds them
  data/          small data files the example needs
  test_*.py      tests, where there are any
```

Most examples run with [uv](https://docs.astral.sh/uv/), which installs what the script needs: `uv run <main>.py`.

Code is under the [MIT License](LICENSE).
