"""The model before the model: no neural network, just counting which character follows the last N. ngram.py code.txt"""
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict

text = open(sys.argv[1]).read()
split = int(len(text) * 0.9)
train, held = text[:split], text[split:]
size = len(set(text))
for n in (1, 2, 4, 8):
    start = time.perf_counter()
    after = defaultdict(Counter)
    for i in range(n, len(train)):
        after[train[i - n:i]][train[i]] += 1
    seconds = time.perf_counter() - start
    total = unseen = 0
    for i in range(n, len(held)):
        c = after.get(held[i - n:i])
        unseen += c is None
        total -= math.log(((c[held[i]] if c else 0) + 0.01) / ((c.total() if c else 0) + 0.01 * size))
    random.seed(1)
    out = "def load_"
    while len(out) < 300 and (c := after.get(out[-n:])):
        out += random.choices(list(c), c.values())[0]
    print(json.dumps({"looks_back": n, "seconds": round(seconds, 2), "contexts": len(after), "held_out_loss": round(total / (len(held) - n), 3),
                      "unseen_percent": round(100 * unseen / (len(held) - n), 1), "sample": out}))
