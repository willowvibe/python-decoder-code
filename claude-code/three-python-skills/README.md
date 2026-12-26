# 3 Claude Code skills for Python

Three small projects, each with one [Claude Code skill](https://code.claude.com/docs/en/skills) already in
`.claude/skills/`. To use a skill in your own project, copy its folder into your project's `.claude/skills/`.

| Project | Skill | How it starts | What it does |
|---|---|---|---|
| [`pytest-style`](pytest-style) | [`SKILL.md`](pytest-style/.claude/skills/pytest-style/SKILL.md) | Claude loads it when tests are written | Five rules for how tests should look |
| [`fix-types`](fix-types) | [`SKILL.md`](fix-types/.claude/skills/fix-types/SKILL.md) | You type `/fix-types` | Starts from the real ruff, mypy and pytest output, and asks for a test with every bug fix |
| [`daily-orders`](daily-orders) | [`SKILL.md`](daily-orders/.claude/skills/daily-orders/SKILL.md) | Claude loads it for revenue questions | Runs a tested script instead of working the rules out again |

**Read a skill before you use it, these included.** `fix-types` runs `check.sh` as soon as you type the command,
and `allowed-tools` lets `fix-types` and `daily-orders` run their own script without asking.

## Try them

You need [uv](https://docs.astral.sh/uv/) and [Claude Code](https://code.claude.com/docs). Start `claude` inside a
project folder, so it finds that project's skill.

```sh
git clone https://github.com/willowvibe/python-decoder-code
cd python-decoder-code/claude-code/three-python-skills/daily-orders
claude
```

| In | Type |
|---|---|
| `pytest-style` | `Write tests for the timers package and run them.` |
| `fix-types` | `/fix-types` |
| `daily-orders` | `What was our revenue on 2026-12-21?` then ask for `2026-12-22`, whose file is broken on purpose |

To compare, move the `.claude` folder away and ask again.

## Without Claude

```sh
cd daily-orders
uv run .claude/skills/daily-orders/scripts/load_day.py 2026-12-21   # 889 paid orders, ₹2,285,261.00
uv run .claude/skills/daily-orders/scripts/load_day.py 2026-12-22   # FAILED: 40 rows have no amount
python3 check_orders.py                                             # the same answer in plain Python
python3 make_orders.py                                              # writes the two data files again
```

```sh
cd fix-types
bash .claude/skills/fix-types/scripts/check.sh   # 22 ruff errors, 6 mypy errors
```

## What to expect

In the video each skill ran twice with and twice without, using Claude Code 2.1.333 and Claude Opus 5.5 on
23 December 2026. The skills didn't make Claude smarter: it found the same bugs either way. They made it do the job
the same way each time. Your runs will differ.

The shop, its orders and its email addresses are made up. `fix-types` has three real bugs in it on purpose.
