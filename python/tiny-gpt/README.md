# A tiny GPT, from scratch

A small GPT in one file of PyTorch (`tiny_gpt.py`). It reads Python code one character at a time and learns to write
more. No graphics card needed.

| File | What it is |
|---|---|
| `tiny_gpt.py` | The model, the training loop and the writing |
| `ngram.py` | The model before the model: only counts which character comes next, no AI |
| `variants.py` | Runs `tiny_gpt.py` with one part changed or removed, and saves the model |
| `writing.py` | Tests a saved model: how much is valid Python, how much is copied |
| `overlap.py` | How much of the exam text was already in the practice text |
| `collect.sh` | Joins the Python files of your own repos into one text file |

## Run it

You need [uv](https://docs.astral.sh/uv/). First make a text file to learn from. I used my own code, which is not
included here, so point `collect.sh` at one or more git repos of yours. A few hundred thousand characters or more
works best.

```sh
git clone https://github.com/willowvibe/python-decoder-code
cd python-decoder-code/python/tiny-gpt
./collect.sh code.txt ~/my-project ~/another-project
uv run ngram.py code.txt
uv run --with torch --with numpy tiny_gpt.py code.txt 3000
```

It prints one line of JSON at a time: the score on text it has never seen (lower is better) and, at some steps, a
sample of what it writes.

The model learns by copying patterns, so it can repeat pieces of its training text. Don't train it on code with
passwords or keys in it, and don't share a model or its samples if the code is private.

## Break it

```sh
mkdir -p models
uv run --with torch --with numpy variants.py peek code.txt 3000 models
uv run --with torch --with numpy writing.py models/peek-3000.pt peek code.txt 100
```

| Name | What changes | My score on unseen text |
|---|---|---|
| `main` | Nothing | 1.30 |
| `no_position` | It no longer knows where each character is | 1.40 |
| `one_layer` | One layer instead of four | 1.57 |
| `no_attention` | It can't look back | 2.68 |
| `peek` | The "never look ahead" rule is gone | 0.02, and it can't write |
| `small_data` | Only the first 60,000 characters | 3.90 |
| `longer` | More checkpoints; run it with 12000 steps | 1.34 |

`writing.py` takes a few minutes. The table is one training run each on a laptop CPU, on my own code. Your scores will differ, because your text is different.

## Read more

- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- [nanoGPT](https://github.com/karpathy/nanoGPT) by Andrej Karpathy
