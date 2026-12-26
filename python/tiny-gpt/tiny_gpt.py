"""A tiny GPT, from scratch: it reads Python code one character at a time and learns to write more.

python tiny_gpt.py code.txt [steps]
"""
import json
import sys
import time

import torch
import torch.nn as nn
import torch.nn.functional as F

BLOCK, BATCH, DIM, HEADS, LAYERS = 128, 32, 160, 5, 4
CHECKPOINTS = (0, 100, 300, 1000, 2000, 3000, 5000)

torch.manual_seed(1337)
text = open(sys.argv[1]).read()
steps = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
chars = sorted(set(text))
to_id = {c: i for i, c in enumerate(chars)}
data = torch.tensor([to_id[c] for c in text])
split = int(len(data) * 0.9)
train, held_out = data[:split], data[split:]


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.norm1, self.norm2 = nn.LayerNorm(DIM), nn.LayerNorm(DIM)
        self.qkv = nn.Linear(DIM, 3 * DIM)
        self.out = nn.Linear(DIM, DIM)
        self.mlp = nn.Sequential(nn.Linear(DIM, 4 * DIM), nn.GELU(), nn.Linear(4 * DIM, DIM))

    def forward(self, x):
        B, T, _ = x.shape
        q, k, v = (t.view(B, T, HEADS, -1).transpose(1, 2) for t in self.qkv(self.norm1(x)).chunk(3, -1))
        scores = q @ k.transpose(-2, -1) / k.shape[-1] ** 0.5
        future = torch.ones(T, T, dtype=torch.bool).triu(1)
        att = scores.masked_fill(future, float("-inf")).softmax(-1)  # look back, never ahead
        x = x + self.out((att @ v).transpose(1, 2).reshape(B, T, DIM))
        return x + self.mlp(self.norm2(x))


class TinyGPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.char = nn.Embedding(len(chars), DIM)
        self.position = nn.Embedding(BLOCK, DIM)
        self.blocks = nn.Sequential(*[Block() for _ in range(LAYERS)])
        self.norm = nn.LayerNorm(DIM)
        self.head = nn.Linear(DIM, len(chars))

    def forward(self, ids):
        x = self.char(ids) + self.position(torch.arange(ids.shape[1]))
        return self.head(self.norm(self.blocks(x)))


def batch(source):
    at = torch.randint(len(source) - BLOCK - 1, (BATCH,))
    return (torch.stack([source[i:i + BLOCK] for i in at]),
            torch.stack([source[i + 1:i + BLOCK + 1] for i in at]))


def loss_on(x, y):
    return F.cross_entropy(model(x).flatten(0, 1), y.flatten())


@torch.no_grad()
def write(prompt="def ", n=300):
    ids = torch.tensor([[to_id[c] for c in prompt]])
    for _ in range(n):
        p = (model(ids[:, -BLOCK:])[:, -1] / 0.7).softmax(-1)
        ids = torch.cat([ids, torch.multinomial(p, 1)], 1)
    return "".join(chars[i] for i in ids[0])


model = TinyGPT()
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
print(json.dumps({"chars": len(text), "alphabet": len(chars), "parameters": sum(p.numel() for p in model.parameters()),
                  "torch": torch.__version__, "threads": torch.get_num_threads()}), flush=True)
start = time.perf_counter()
for step in range(steps + 1):
    if step in CHECKPOINTS or step % 250 == 0:
        with torch.no_grad():
            held = sum(loss_on(*batch(held_out)).item() for _ in range(10)) / 10
        row = {"step": step, "seconds": round(time.perf_counter() - start, 1), "held_out_loss": round(held, 3)}
        if step in CHECKPOINTS:
            row["sample"] = write()
        print(json.dumps(row), flush=True)
    loss = loss_on(*batch(train))
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
