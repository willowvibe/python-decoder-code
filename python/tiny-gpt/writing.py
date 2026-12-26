"""Writing tests: how much is valid Python, how much is copied, at three temperatures.

writing.py MODEL_FILE CHANGE code.txt [samples]   -> one JSON line per temperature
Copied = longest piece found word for word in the training text, with every run of spaces counted as one.
Valid Python = the first function of each sample, cut at the next line that starts in column 0, accepted by compile().
"""
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import torch  # noqa: E402

path, change, data_file = sys.argv[1:4]
n_samples = int(sys.argv[4]) if len(sys.argv) > 4 else 200
here = Path(__file__).parent
spec = (here / "variants.py").read_text().split("name, data, steps, out")[0]
ns = {"__file__": str(here / "variants.py")}
exec(spec, ns)
source = (here / "tiny_gpt.py").read_text().split("optimizer = torch.optim")[0]
for old, new in ns["CHANGES"][change]:
    if old in source:
        source = source.replace(old, new)
sys.argv = ["tiny_gpt.py", data_file, "0"]
g = {}
exec(compile(source, "tiny_gpt.py", "exec"), g)
model = g["model"]
model.load_state_dict(torch.load(path))
model.eval()
chars, to_id, BLOCK = g["chars"], g["to_id"], g["BLOCK"]


@torch.no_grad()
def score(ids, batches=60):
    torch.manual_seed(7)
    return sum(g["loss_on"](*g["batch"](ids)).item() for _ in range(batches)) / batches


@torch.no_grad()
def write_many(prompt, count, n=400, temperature=0.7):
    torch.manual_seed(11)
    ids = torch.tensor([[to_id[c] for c in prompt]] * count)
    for _ in range(n):
        p = (model(ids[:, -BLOCK:])[:, -1] / temperature).softmax(-1)
        ids = torch.cat([ids, torch.multinomial(p, 1)], 1)
    return ["".join(chars[i] for i in row) for row in ids]


def first_function(s):
    lines = s.split("\n")
    end = next((i for i, line in enumerate(lines[1:], 1) if line and not line[0].isspace()), None)
    return None if end is None else "\n".join(lines[:end]).rstrip() + "\n"


def valid(code):
    try:
        compile(code, "x", "exec")
        return True
    except (SyntaxError, ValueError):
        return False


trained_on = " ".join(g["text"][:g["split"]].split())


def longest_copy(s):
    s, best, i = " ".join(s.split()), "", 0
    while i + len(best) < len(s):
        while i + len(best) < len(s) and s[i:i + len(best) + 1] in trained_on:
            best = s[i:i + len(best) + 1]
        i += 1
    return best


for temperature in (0.2, 0.7, 1.2):
    samples = write_many("def ", n_samples, 700, temperature)
    done = [f for f in map(first_function, samples) if f]
    good = sorted((f for f in done if valid(f)), key=len)
    copies = sorted((longest_copy(s) for s in samples[:30]), key=len)
    print(json.dumps({"model": Path(path).stem, "temperature": temperature, "samples": n_samples, "finished_functions": len(done),
                      "valid_python": len(good), "valid_examples": good[-5:], "copy_median_chars": len(copies[15]),
                      "copy_longest_chars": len(copies[-1]), "copy_longest": copies[-1], "first_samples": samples[:4]}), flush=True)
