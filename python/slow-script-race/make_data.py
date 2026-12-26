"""Make a web-server log as CSV: python make_data.py access.csv 10000000  (same seed, same file)."""
import random
import sys

path, rows = sys.argv[1], int(sys.argv[2])
rng = random.Random(42)
endpoints = ["/", "/login", "/search", "/cart", "/checkout", "/api/orders", "/api/users", "/api/items",
             "/static/app.js", "/health"]
base = [40, 90, 180, 70, 260, 120, 60, 80, 8, 3]
block = []
for i in range(200_000):  # a block of varied rows, repeated with new timestamps
    e = rng.randrange(10)
    ms = int(base[e] * rng.lognormvariate(0, 0.6)) + 1
    status = rng.choices((200, 304, 404, 500), (90, 5, 3, 2))[0]
    block.append(f",{endpoints[e]},{status},{ms}\n")
with open(path, "w") as f:
    f.write("ts,endpoint,status,ms\n")
    t = 1_767_225_600
    for start in range(0, rows, len(block)):
        n = min(len(block), rows - start)
        f.writelines([f"{t + (start + i) // 100}{block[i]}" for i in range(n)])
