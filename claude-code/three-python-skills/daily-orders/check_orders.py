"""Work out 21 Dec again without DuckDB, from one file and from both files together."""
import csv
from datetime import datetime, timedelta
from pathlib import Path

D = Path(__file__).parent / "data"
read = lambda day: list(csv.DictReader((D / f"orders_{day}.csv").open()))
ist = lambda r: str((datetime.strptime(r["created_at"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=5, minutes=30)).date())


def answer(rows, skip_test=True, day=ist):
    last = {r["order_id"]: r for r in sorted(rows, key=lambda r: r["updated_at"])}.values()
    keep = [r for r in last if r["status"] == "paid" and day(r) == "2026-12-21" and not (skip_test and r["email"].endswith("@test.shop"))]
    return len(keep), sum(int(r["amount"] or 0) for r in keep) / 100, sum(r["amount"] == "" for r in keep)


a, b = read("2026-12-21"), read("2026-12-22")
print("house rules, one file  ", answer(a))
print("house rules, both files", answer(a + b))
print("with test accounts     ", answer(a + b, skip_test=False))
print("UTC day, with test     ", answer(a + b, skip_test=False, day=lambda r: r["created_at"][:10]))
print("every row in the file  ", len(a), sum(int(r["amount"]) for r in a) / 100)
