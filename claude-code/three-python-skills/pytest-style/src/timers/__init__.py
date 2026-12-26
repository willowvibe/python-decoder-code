"""Kitchen timers: parse '1h30m' style text and load saved timers."""
import json
import re
from pathlib import Path

_PART = re.compile(r"(\d+)([hms])")
_SECONDS = {"h": 3600, "m": 60, "s": 1}
MAX_SECONDS = 24 * 3600


def parse_duration(text: str) -> int:
    """'1h30m' -> 5400 seconds."""
    text = text.strip().lower()
    if not text or _PART.sub("", text):
        raise ValueError(f"bad duration: {text!r}")
    units = [unit for _, unit in _PART.findall(text)]
    if len(units) != len(set(units)):
        raise ValueError(f"repeated unit: {text!r}")
    total = sum(int(n) * _SECONDS[unit] for n, unit in _PART.findall(text))
    if total > MAX_SECONDS:
        raise ValueError(f"longer than a day: {text!r}")
    return total


def load_timers(path: Path) -> dict[str, int]:
    """Read {"tea": "3m"} from a JSON file. A missing file means no timers."""
    if not path.exists():
        return {}
    return {name: parse_duration(text) for name, text in json.loads(path.read_text()).items()}
