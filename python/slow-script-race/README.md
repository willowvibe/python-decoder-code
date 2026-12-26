# One slow script, made fast

The same report from the same web log, written several ways: plain Python, Python with one better idea, Polars and
Rust. Each version prints requests, server errors, average and p95 latency for every endpoint, and `race.py` checks
that every answer is identical.

| File | What it is |
|---|---|
| `report.py` | The original loop |
| `report_tuned.py` | Plain Python: count identical lines first, then do the maths once per distinct line |
| `report_cores.py` | The original loop on every CPU core |
| `report_polars.py`, `report_polars_streaming.py` | Polars, and Polars with its streaming engine |
| `rust/src/main.rs`, `rust/src/bin/threads.rs` | Rust on one thread, and on every core (standard library only) |
| `make_data.py` | Writes the made-up log |
| `race.py` | Times every version the same way |

## Run it

You need [uv](https://docs.astral.sh/uv/), and [Rust](https://rustup.rs) for the Rust versions.

```sh
git clone https://github.com/willowvibe/python-decoder-code
cd python-decoder-code/python/slow-script-race
uv run make_data.py access.csv 10000000   # about 270 MB; use 1000000 for a quick try
uv run --python 3.15 report.py access.csv
uv run --python 3.15 report_tuned.py access.csv
uv run --with polars report_polars.py access.csv
```

Python's JIT is one setting, and PyPy needs no code changes:

```sh
PYTHON_JIT=1 uv run --python 3.15 report.py access.csv
uv run --python pypy report.py access.csv
```

Rust. The word I left out in the video is `--release`:

```sh
cargo build --release --manifest-path rust/Cargo.toml
rust/target/release/report access.csv
rust/target/release/threads access.csv
```

## Race them

`race.py` takes the file, the number of rounds, a log file, then `name=command` pairs. The first one is the baseline.
It works on Linux and macOS (it uses `fork`; on macOS the memory column is wrong, because the units differ).

```sh
uv venv --python 3.15 && uv pip install polars
P=.venv/bin/python
$P race.py access.csv 5 race.jsonl "python=$P report.py" "jit=PYTHON_JIT=1 $P report.py" "tuned=$P report_tuned.py" \
  "cores=$P report_cores.py" "polars=$P report_polars.py" "rust=rust/target/release/report" \
  "rust_threads=rust/target/release/threads"
```

## What I got

10 million lines, median of 5 runs, file already in memory, on a laptop in normal use (Ryzen 7 7735HS, 8 cores,
16 threads) on 23 December 2026. Python 3.15.2, PyPy 8.0.1, Polars 2.2.0, Rust 1.100.1.

| Version | Seconds |
|---|---|
| Plain Python | 3.78 |
| Plain Python with the JIT | 3.34 |
| PyPy | 2.35 |
| Plain Python, counting identical lines first | 1.92 |
| Rust, one thread | 1.03 (7.84 without `--release`) |
| Polars | 0.85 |
| The Python loop on every core | 0.79 |
| Rust on every core | 0.158 |

Your numbers will differ. The log is made up and has many repeated lines, which is what makes `report_tuned.py` fast;
on a log where every line is different it would not help.
