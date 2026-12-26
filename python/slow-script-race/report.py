"""Requests, server errors, average and p95 latency for every endpoint in a web log."""
import sys


def report(path):
    stats = {}
    with open(path) as f:
        next(f)
        for line in f:
            ts, endpoint, status, ms = line.split(",")
            ms = int(ms)
            s = stats.get(endpoint)
            if s is None:
                s = stats[endpoint] = [0, 0, 0, [0] * 5001]
            s[0] += 1
            if status >= "500":
                s[1] += 1
            s[2] += ms
            s[3][min(ms, 5000)] += 1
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
