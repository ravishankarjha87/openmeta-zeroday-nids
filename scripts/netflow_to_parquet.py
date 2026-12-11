"""Turn a multi-GB NetFlow v2/v3 CSV into a small, stratified parquet file.

Two streaming passes, so memory stays around 1-2 GB whatever the CSV size:
  pass 1  count flows per Attack label (reads one column)
  pass 2  keep each row with probability min(1, cap / count[label]), seeded

Before dropping them, the flow start timestamp is turned into a 'day' column
(UTC date), so the benchmark can score same-day benign traffic.
Identifier and timestamp columns are dropped here (they are never features).

    python scripts/netflow_to_parquet.py "path/to/NF-CICIDS2018-v3.csv" \
        data/netflow/NF-CICIDS2018-v3.parquet --max-benign 1000000 --max-per-class 200000
"""
import argparse
import os
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

DROP = ["IPV4_SRC_ADDR", "IPV4_DST_ADDR", "L4_SRC_PORT", "L4_DST_PORT",
        "FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "Dataset", "Label"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("out")
    ap.add_argument("--max-benign", type=int, default=1_000_000)
    ap.add_argument("--max-per-class", type=int, default=200_000)
    ap.add_argument("--chunksize", type=int, default=1_000_000)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    t0 = time.time()

    counts = pd.Series(dtype="int64")
    for ch in pd.read_csv(a.csv, usecols=["Attack"], chunksize=a.chunksize * 4):
        counts = counts.add(ch["Attack"].astype(str).str.strip().value_counts(), fill_value=0)
    counts = counts.astype("int64").sort_values(ascending=False)
    print("pass 1 (label counts):\n" + counts.to_string(), flush=True)
    keep_p = {lab: min(1.0, (a.max_benign if lab.lower() == "benign" else a.max_per_class) / n)
              for lab, n in counts.items()}

    rng = np.random.default_rng(a.seed)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    writer, schema, kept = None, None, 0
    for i, ch in enumerate(pd.read_csv(a.csv, chunksize=a.chunksize, low_memory=False)):
        lab = ch["Attack"].astype(str).str.strip()
        p = lab.map(keep_p).fillna(1.0).to_numpy()
        ch = ch.loc[rng.random(len(ch)) < p].copy()
        ch["Attack"] = lab.loc[ch.index]
        if "FLOW_START_MILLISECONDS" in ch:
            ch["day"] = pd.to_datetime(ch["FLOW_START_MILLISECONDS"], unit="ms", utc=True,
                                       errors="coerce").dt.strftime("%Y-%m-%d").fillna("NA")
        ch = ch.drop(columns=[c for c in DROP if c in ch.columns])
        for c in ch.columns:
            if c not in ("Attack", "day"):
                ch[c] = pd.to_numeric(ch[c], errors="coerce").astype("float64")
        tbl = pa.Table.from_pandas(ch, preserve_index=False)
        if writer is None:
            schema = tbl.schema
            writer = pq.ParquetWriter(a.out, schema, compression="zstd")
        writer.write_table(tbl.cast(schema))
        kept += len(ch)
        print(f"  chunk {i}: kept {kept:,} rows so far ({time.time() - t0:.0f}s)", flush=True)
    writer.close()
    out = pd.read_parquet(a.out, columns=["Attack"])["Attack"].value_counts()
    print(f"wrote {a.out}: {kept:,} rows in {time.time() - t0:.0f}s\n" + out.to_string())


if __name__ == "__main__":
    main()
