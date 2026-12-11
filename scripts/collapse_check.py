"""Direct embedding-collapse check (reviewer point A2).

The benchmark runs do not save encoders, so this script rebuilds each fold exactly as
zdbench.run does (same make_fold, preprocessing and seed) and retrains four encoders:
OpenMeta, OpenMeta-ReLU, ProtoNet (ReLU + L2, earlier work) and ProtoNet-noReLU.
On the test embeddings (known test flows + held-out family) it reports

  dead_frac  fraction of embedding dimensions that are exactly zero for every flow
  eff_rank   effective rank exp(H(p)), p = normalised singular values of the centred
             embedding matrix (1 = all variance on one direction; max = embedding size)
  n_unique   number of distinct embedding vectors (rounded to 1e-6), capped sample of 20k

Run from benchmark/:
    python scripts/collapse_check.py --configs configs/cicids2017.yaml \
        configs/nf_cicids2018_v3.yaml configs/nf_unsw_nb15_v3.yaml --seed 0
Output: results_v3/collapse_check/collapse_check.csv (+ log.txt)
"""
from __future__ import annotations

import argparse
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from zdbench import data as D  # noqa: E402
from zdbench import nets  # noqa: E402
from zdbench import openmeta as OM  # noqa: E402
from zdbench.preprocess import Preprocessor  # noqa: E402
from zdbench.run import load_cfg  # noqa: E402
from zdbench.splits import eligible_families, make_fold  # noqa: E402


def stats(Z: np.ndarray, rng) -> dict:
    dead = np.all(Z == 0, axis=0)
    Zc = Z - Z.mean(0)
    s = np.linalg.svd(Zc[rng.choice(len(Zc), min(20000, len(Zc)), replace=False)], compute_uv=False)
    p = s / s.sum() if s.sum() > 0 else np.ones_like(s) / len(s)
    p = p[p > 0]
    eff = float(np.exp(-(p * np.log(p)).sum())) if s.sum() > 0 else 0.0
    sub = Z[rng.choice(len(Z), min(20000, len(Z)), replace=False)]
    n_unique = len(np.unique(np.round(sub, 6), axis=0))
    return {"dim": Z.shape[1], "dead_frac": float(dead.mean()), "n_dead": int(dead.sum()),
            "eff_rank": eff, "n_unique": n_unique}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", nargs="+", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--families", nargs="*")
    ap.add_argument("--out", default="results_v3/collapse_check")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    logf = open(os.path.join(a.out, "log.txt"), "a")

    def log(msg):
        print(msg, flush=True)
        logf.write(msg + "\n"); logf.flush()

    log(f"zdbench v3 | collapse check | output folder: {os.path.abspath(a.out)} | "
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} | torch device {nets.device()}")
    rows = []
    for path in a.configs:
        cfg = load_cfg(path)
        df, _, cats = D.load_cached(cfg, cfg.get("cache_dir", "cache"))
        fams = eligible_families(df, cfg["split"]["min_family_size"])
        if a.families:
            fams = [f for f in fams if f in a.families]
        lab = df["label"].to_numpy()
        for F in fams:
            t0 = time.time()
            s = a.seed
            fold = make_fold(df, F, s, cfg)
            pre = Preprocessor(cats, cfg["preprocess"]["log_transform"], cfg["preprocess"]["max_categories"],
                               cfg["preprocess"]["clip"]).fit(df.iloc[fold.train_idx])
            X = lambda idx: pre.transform(df.iloc[idx])
            Xtr = X(fold.train_idx)
            Xev = np.vstack([X(fold.test_idx), X(fold.novel_idx)])
            classes = sorted(np.unique(lab[fold.train_idx]))
            cmap = {c: i for i, c in enumerate(classes)}
            ytr = np.array([cmap[c] for c in lab[fold.train_idx]], dtype=np.int64)
            benign = cmap.get(D.BENIGN)
            om = cfg["models"]["openmeta"]
            pn = cfg["models"]["protonet"]
            encs = {
                "OpenMeta": lambda: OM.train_openmeta(Xtr, ytr, benign, {**om}, s),
                "OpenMeta-ReLU": lambda: OM.train_openmeta(Xtr, ytr, benign, {**om, "final_relu": True}, s),
                "ProtoNet": lambda: nets.train_protonet(Xtr, ytr, pn, s),
                "ProtoNet-noReLU": lambda: nets.train_protonet(Xtr, ytr, {**pn, "final_relu": False}, s),
            }
            for name, fit in encs.items():
                net = fit()
                Z = nets.embed(net, Xev)
                r = {"dataset": cfg["name"], "held_out": F, "seed": s, "encoder": name,
                     **stats(Z, np.random.default_rng(s))}
                rows.append(r)
                log(f"  {cfg['name']:20s} {F:15s} {name:16s} dim={r['dim']:3d} dead={r['n_dead']:3d} "
                    f"({r['dead_frac']:.2f}) eff_rank={r['eff_rank']:6.2f} unique={r['n_unique']}")
            pd.DataFrame(rows).to_csv(os.path.join(a.out, "collapse_check.csv"), index=False)
            log(f"[done] {cfg['name']} {F} in {time.time() - t0:.0f}s")
    out = pd.DataFrame(rows)
    summ = out.groupby(["dataset", "encoder"])[["dead_frac", "eff_rank", "n_unique"]].agg(["mean", "min", "max"])
    summ.to_csv(os.path.join(a.out, "collapse_summary.csv"))
    log(summ.round(3).to_string())


if __name__ == "__main__":
    sys.exit(main())
