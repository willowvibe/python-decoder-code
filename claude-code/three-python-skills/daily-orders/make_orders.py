"""Write made-up shop exports to data. Same seed, same files.

One stream of orders; each export is a 30-hour window of it, so neighbouring files repeat the same orders where they overlap.
"""
import csv, random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path(__file__).parent / "data"
T0 = datetime(2026, 12, 20, 15)
DAY = timedelta(days=1)
fmt = "%Y-%m-%dT%H:%M:%SZ"


def stream(seed: int = 21) -> list[list]:
    rng, rows = random.Random(seed), []
    for i, at in enumerate(sorted(T0 + timedelta(seconds=rng.randrange(54 * 3600)) for _ in range(2160))):
        mail = f"user{rng.randrange(400)}@" + ("test.shop" if rng.random() < 0.03 else "mail.com")
        amount = rng.randrange(9900, 499900, 100)
        rows.append([f"{100001 + i}", at, at, mail, "paid", amount])
        if rng.random() < 0.08:  # a later update of the same order arrives as a second row
            later = at + timedelta(minutes=rng.randrange(5, 120))
            rows.append([f"{100001 + i}", at, later, mail, rng.choice(["paid", "refunded"]), amount])
    return rows


def export(name: str, start: datetime, rows: list[list], blank: int = 0) -> None:
    rng = random.Random(name)
    end = start + timedelta(hours=30)
    part = [list(r) for r in rows if start <= r[1] and r[2] < end]
    if blank:  # a broken export: some amounts are missing, only in the hours the other file doesn't have
        for r in rng.sample([r for r in part if r[1] >= start + timedelta(hours=6)], blank):
            r[5] = ""
    rng.shuffle(part)
    with (OUT / f"orders_{name}.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "created_at", "updated_at", "email", "status", "amount"])
        w.writerows([r[0], r[1].strftime(fmt), r[2].strftime(fmt), *r[3:]] for r in part)


orders = stream()
export("2026-12-21", T0, orders)
export("2026-12-22", T0 + DAY, orders, blank=40)
