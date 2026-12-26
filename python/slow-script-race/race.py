"""Time every version the same way: python race.py access.csv ROUNDS out.jsonl [key=command ...]

Whole-process wall time and peak memory, file already in the page cache, versions interleaved in each round.
Every output must equal the plain-Python one.
"""
import json
import os
import statistics
import sys
import time

csv, rounds, out, *specs = sys.argv[1:]
versions = [s.split("=", 1) for s in specs]
open(csv, "rb").read()


def run(command):
    env = dict(os.environ)
    argv = command.split()
    while "=" in argv[0]:
        k, v = argv.pop(0).split("=", 1)
        env[k] = v
    r, w = os.pipe()
    t = time.perf_counter()
    pid = os.fork()
    if pid == 0:
        os.dup2(w, 1)
        os.close(r)
        os.execvpe(argv[0], argv + [csv], env)
    os.close(w)
    with os.fdopen(r) as f:
        text = f.read()
    _, code, usage = os.wait4(pid, 0)
    assert code == 0, command
    return time.perf_counter() - t, usage.ru_maxrss / 1024, usage.ru_utime + usage.ru_stime, text


times, reference = {}, None
with open(out, "a") as log:
    for i in range(int(rounds)):
        for key, command in versions:
            wall, rss, cpu, text = run(command)
            reference = reference or text
            row = {"round": i, "version": key, "wall_s": round(wall, 3), "cpu_s": round(cpu, 3), "peak_mb": round(rss),
                   "same_output": text == reference, "load1": os.getloadavg()[0], "command": command}
            log.write(json.dumps(row) + "\n")
            times.setdefault(key, []).append(row)
base = statistics.median(r["wall_s"] for r in times[versions[0][0]])
for key, rows in times.items():
    m = statistics.median(r["wall_s"] for r in rows)
    print(f"{key:12} median {m:7.3f} s  min {min(r['wall_s'] for r in rows):.3f} max {max(r['wall_s'] for r in rows):.3f}"
          f"  {base / m:5.1f}x  peak {max(r['peak_mb'] for r in rows)} MB  same={all(r['same_output'] for r in rows)}")
print(reference)
