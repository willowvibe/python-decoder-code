"""The same report, rewritten with Polars, using its streaming engine (less memory)."""
import sys

import polars as pl

df = (
    pl.scan_csv(sys.argv[1])
    .group_by("endpoint")
    .agg(
        n=pl.len(),
        errors=(pl.col("status") >= 500).sum(),
        avg=pl.col("ms").mean(),
        p95=pl.col("ms").quantile(0.95, "higher"),
    )
    .sort("endpoint")
    .collect(engine="streaming")
)
for endpoint, n, errors, avg, p95 in df.iter_rows():
    print(f"{endpoint},{n},{errors},{avg:.2f},{int(p95)}")
