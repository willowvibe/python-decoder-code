"""Runs tiny_gpt.py with ONE named change, and saves the model at each checkpoint: variants.py NAME code.txt STEPS OUTDIR"""
import sys
from pathlib import Path

MASK = 'att = scores.masked_fill(future, float("-inf")).softmax(-1)  # look back, never ahead'
CHANGES = {
    "main": [],
    "peek": [(MASK, "att = scores.softmax(-1)")],
    "no_attention": [("x = x + self.out((att @ v).transpose(1, 2).reshape(B, T, DIM))", "pass")],
    "no_position": [("x = self.char(ids) + self.position(torch.arange(ids.shape[1]))", "x = self.char(ids)")],
    "one_layer": [("BLOCK, BATCH, DIM, HEADS, LAYERS = 128, 32, 160, 5, 4", "BLOCK, BATCH, DIM, HEADS, LAYERS = 128, 32, 160, 5, 1")],
    "longer": [("3000, 5000)", "3000, 6000, 9000, 12000)")],
    "small_data": [("text = open(sys.argv[1]).read()", "text = open(sys.argv[1]).read()[:60_000]")],
}
name, data, steps, out = sys.argv[1:5]
source = Path(__file__).with_name("tiny_gpt.py").read_text()
save = 'row["sample"] = write()'
for old, new in CHANGES[name] + [(save, f'{save}; torch.save(model.state_dict(), r"{out}/{name}-%d.pt" % step)')]:
    assert source.count(old) == 1, old
    source = source.replace(old, new)
sys.argv = ["tiny_gpt.py", data, steps]
exec(compile(source, f"tiny_gpt.py[{name}]", "exec"), {"__name__": "__main__"})
