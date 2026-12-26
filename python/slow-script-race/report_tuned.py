"""The same report in plain Python: count identical lines first, then do the maths once per distinct line."""
import sys
from collections import Counter


def report(path):
    with open(path) as f:
        next(f)
        counts = Counter(line.partition(",")[2] for line in f)
    stats = {}
    for rest, n in counts.items():
        endpoint, status, ms = rest.split(",")
        ms = int(ms)
        s = stats.setdefault(endpoint, [0, 0, 0, [0] * 5001])
        s[0] += n
        if status >= "500":
            s[1] += n
        s[2] += ms * n
        s[3][min(ms, 5000)] += n
    return stats


def p95(hist, n):
    seen = 0
    for ms, count in enumerate(hist):
        seen += count
        if seen >= n * 0.95:
            return ms


if __name__ == "__main__":
    for endpoint, (n, errors, total, hist) in sorted(report(sys.argv[1]).items()):
        print(f"{endpoint},{n},{errors},{total / n:.2f},{p95(hist, n)}")
