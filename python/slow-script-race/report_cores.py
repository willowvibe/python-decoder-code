"""The original loop, unchanged, on every CPU core: each process reads its own slice of the file."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor


def part(job):
    path, start, end = job
    stats = {}
    with open(path, "rb") as f:
        f.seek(start)
        f.readline()  # the header, or the end of a line the previous slice reads
        while f.tell() <= end:
            lines = f.readlines(1 << 20) if end - f.tell() > 2 << 20 else [f.readline()]
            if not lines[0]:
                break
            for line in lines:
                ts, endpoint, status, ms = line.split(b",")
                ms = int(ms)
                s = stats.get(endpoint)
                if s is None:
                    s = stats[endpoint] = [0, 0, 0, [0] * 5001]
                s[0] += 1
                if status >= b"500":
                    s[1] += 1
                s[2] += ms
                s[3][min(ms, 5000)] += 1
    return stats


def report(path, workers):
    size = os.path.getsize(path)
    cuts = [size * i // workers for i in range(workers + 1)]
    total = {}
    with ProcessPoolExecutor(workers) as pool:
        for stats in pool.map(part, [(path, a, b) for a, b in zip(cuts, cuts[1:])]):
            for endpoint, (n, errors, ms, hist) in stats.items():
                t = total.setdefault(endpoint.decode(), [0, 0, 0, [0] * 5001])
                t[0] += n
                t[1] += errors
                t[2] += ms
                t[3] = [a + b for a, b in zip(t[3], hist)]
    return total


def p95(hist, n):
    seen = 0
    for ms, count in enumerate(hist):
        seen += count
        if seen >= n * 0.95:
            return ms


if __name__ == "__main__":
    for endpoint, (n, errors, total, hist) in sorted(report(sys.argv[1], os.cpu_count()).items()):
        print(f"{endpoint},{n},{errors},{total / n:.2f},{p95(hist, n)}")
