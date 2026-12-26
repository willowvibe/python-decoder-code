# /// script
# requires-python = ">=3.12"
# dependencies = ["duckdb", "pytz"]
# ///
"""Load one day of orders: latest row per order, no test accounts, paid only, days in India time."""
import sys
from datetime import date
from pathlib import Path

import duckdb

day = date.fromisoformat(sys.argv[1]).isoformat()
src, out = Path(f"data/orders_{day}.csv"), Path(f"out/orders_{day}.parquet")

db = duckdb.connect()
db.execute("SET TimeZone = 'UTC'")
db.execute(f"CREATE TABLE raw AS SELECT * FROM read_csv('{src}')")
empty = db.execute("SELECT count(*) FROM raw WHERE amount IS NULL OR amount <= 0").fetchone()[0]
if empty:
    sys.exit(f"FAILED: {empty} rows have no amount. Nothing was written.")

db.execute(f"""
    CREATE TABLE orders AS
    SELECT * FROM (
        SELECT * FROM raw
        QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC) = 1
    )
    WHERE email NOT LIKE '%@test.shop'
      AND status = 'paid'
      AND CAST(created_at::TIMESTAMPTZ AT TIME ZONE 'Asia/Kolkata' AS DATE) = DATE '{day}'
""")
out.parent.mkdir(exist_ok=True)
db.execute(f"COPY orders TO '{out}' (FORMAT parquet)")
rows = db.execute("SELECT count(*) FROM raw").fetchone()[0]
n, paise = db.execute("SELECT count(*), sum(amount) FROM orders").fetchone()
print(f"{day}: {rows} rows read, {n} paid orders kept")
print(f"revenue: ₹{paise / 100:,.2f}")
print(f"wrote {out}")
