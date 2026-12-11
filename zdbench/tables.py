"""Build every result table from the raw per-run JSON files. Nothing is typed by hand.

Aggregation: for each seed, average over held-out families (macro over folds);
then report mean ± std over seeds. Per-fold tables report mean ± std over seeds.
"""
from __future__ import annotations

import glob
import json
import os
from typing import Dict, List

import numpy as np
import pandas as pd

from .stats import friedman_ranks, paired_wilcoxon

DET_METRICS = [("AUROC", True), ("FPR@95TPR", False), ("TPR@1%FPR", True),
               ("thr_DetectionRate", True), ("thr_FAR_benign", False),
               ("thr_FAR_benign_sameday", False),
               ("cf1_DR", True), ("cf1_FAR_benign", False), ("cf1_FAR_sameday", False),
               ("cf5_DR", True), ("cf5_FAR_benign", False)]
FS_METRICS = [("macroF1", True), ("novelF1", True)]


def load_runs(run_dir: str):
    det, fs, info = [], [], []
    for f in sorted(glob.glob(os.path.join(run_dir, "*.json"))):
        r = json.load(open(f))
        for d in r["detection"]:
            det.append({**d, "held_out": r["held_out"], "seed": r["seed"]})
        for d in r.get("fewshot", []):
            fs.append({**d, "held_out": r["held_out"], "seed": r["seed"]})
        info.append({"held_out": r["held_out"], "seed": r["seed"], "meta_val": r["meta_val"],
                     **r["fold_info"], **{f"chosen_{k}": v for k, v in r.get("chosen", {}).items()}})
    return pd.DataFrame(det), pd.DataFrame(fs), pd.DataFrame(info)


def _pm(mean, std, digits=3):
    if pd.isna(mean):
        return "n/a"
    return f"{mean:.{digits}f} ± {std:.{digits}f}"


def summary_over_seeds(df, keys: List[str], metrics: List[str]):
    per_seed = df.groupby(keys + ["seed"])[metrics].mean()
    g = per_seed.groupby(keys)
    return g.mean(), g.std(ddof=1).fillna(0.0), g.size()


def _write(df: pd.DataFrame, path_noext: str, caption: str, banner: str):
    df.to_csv(path_noext + ".csv", index=True)
    md = df.to_markdown() if hasattr(df, "to_markdown") else df.to_string()
    with open(path_noext + ".md", "w") as fh:
        fh.write(banner + f"**{caption}**\n\n" + md + "\n")
    with open(path_noext + ".tex", "w") as fh:
        fh.write(("% " + banner.strip().replace("\n", "\n% ") + "\n") if banner else "")
        fh.write(df.to_latex(escape=True, caption=caption))


def build_tables(run_dir: str, out_dir: str, cfg: Dict) -> List[str]:
    os.makedirs(out_dir, exist_ok=True)
    det, fs, info = load_runs(run_dir)
    if det.empty:
        return []
    banner = cfg.get("tables", {}).get("banner", "")
    if banner:
        banner = f"> {banner}\n\n"
    name = cfg["name"]
    ref = cfg.get("tables", {}).get("reference_method", "ProtoNet")
    written = []
    n_seeds = det["seed"].nunique()
    n_folds = det["held_out"].nunique()
    note = f"{n_folds} held-out families x {n_seeds} seeds"

    # T1 detection summary
    mets = [m for m, _ in DET_METRICS if m in det and det[m].notna().any()]
    mean, std, _ = summary_over_seeds(det, ["method"], mets)
    t1 = pd.DataFrame({m: [_pm(mean.loc[i, m], std.loc[i, m]) for i in mean.index] for m in mets},
                      index=mean.index).loc[mean["AUROC"].sort_values(ascending=False).index]
    p = os.path.join(out_dir, "T1_detection_summary"); _write(t1, p,
        f"{name}: unseen-family detection, mean ± std over seeds ({note}). Positive = held-out family. "
        f"thr_* use a threshold fixed on known validation data at {cfg['detection']['alpha']:.0%} target FAR; "
        f"cf1_*/cf5_* use a conformal threshold on BENIGN validation flows at 1%/5% target benign FAR "
        f"(DR = novel detection rate, FAR_benign / FAR_sameday = realised benign false-alarm rate on test).", banner)
    written.append(p)

    # T2 per-fold AUROC
    mean, std, _ = summary_over_seeds(det, ["held_out", "method"], ["AUROC"])
    t2 = pd.Series([_pm(a, b) for a, b in zip(mean["AUROC"], std["AUROC"])],
                   index=mean.index).unstack("held_out")
    p = os.path.join(out_dir, "T2_auroc_per_family"); _write(t2, p,
        f"{name}: AUROC per held-out family, mean ± std over {n_seeds} seeds", banner); written.append(p)

    # T2b per-fold same-day benign FAR (day confound)
    if det["thr_FAR_benign_sameday"].notna().any():
        mean, std, _ = summary_over_seeds(det, ["held_out", "method"], ["thr_FAR_benign_sameday"])
        t = pd.Series([_pm(a, b) for a, b in zip(mean.iloc[:, 0], std.iloc[:, 0])],
                      index=mean.index).unstack("held_out")
        p = os.path.join(out_dir, "T2b_sameday_benign_FAR_per_family"); _write(t, p,
            f"{name}: false-alarm rate on benign flows from the held-out family's capture day(s)", banner)
        written.append(p)

    # T3 few-shot
    if not fs.empty:
        mean, std, _ = summary_over_seeds(fs, ["method", "K"], ["macroF1", "novelF1"])
        ci = fs.groupby(["method", "K"])["macroF1_ci95"].mean()
        t3 = pd.DataFrame({
            "macroF1": [_pm(mean.loc[i, "macroF1"], std.loc[i, "macroF1"]) for i in mean.index],
            "mean episode CI95 (macroF1)": [f"± {ci.loc[i]:.3f}" for i in mean.index],
            "novelF1": [_pm(mean.loc[i, "novelF1"], std.loc[i, "novelF1"]) for i in mean.index],
        }, index=mean.index).unstack("K")
        eps = int(fs["episodes"].iloc[0]); nway = sorted(fs["n_way"].unique().tolist())
        p = os.path.join(out_dir, "T3_fewshot"); _write(t3, p,
            f"{name}: few-shot cold start ({nway}-way, {eps} episodes per run), mean ± std over seeds", banner)
        written.append(p)

    # T4 statistics
    tests = []
    for m, hb in DET_METRICS[:3]:
        tests.append(paired_wilcoxon(det, m, ref, hb))
    if not fs.empty:
        for K in sorted(fs["K"].unique()):
            sub = fs[fs["K"] == K]
            fs_ref = cfg.get("tables", {}).get("fewshot_reference", "ProtoNet")
            t = paired_wilcoxon(sub, "macroF1", fs_ref, True)
            if len(t):
                t["metric"] = f"macroF1@K={K}"
            tests.append(t)
    t4 = pd.concat([t for t in tests if len(t)], ignore_index=True) if any(len(t) for t in tests) else pd.DataFrame()
    if len(t4):
        p = os.path.join(out_dir, "T4_wilcoxon"); _write(t4.set_index(["metric", "method"]).round(4), p,
            f"{name}: paired Wilcoxon signed-rank vs reference over (family, seed) pairs, Holm-corrected", banner)
        written.append(p)
    # T4b: conservative variant, one pair per held-out family (seeds averaged first),
    # because runs of the same family under different seeds are not independent
    fam_det = det.groupby(["held_out", "method"], as_index=False)[[m for m, _ in DET_METRICS[:3]]].mean()
    fam_det["seed"] = 0
    t4b = [paired_wilcoxon(fam_det, m, ref, hb) for m, hb in DET_METRICS[:3]]
    t4b = [t for t in t4b if len(t)]
    if t4b:
        p = os.path.join(out_dir, "T4b_wilcoxon_family_level")
        _write(pd.concat(t4b, ignore_index=True).set_index(["metric", "method"]).round(4), p,
               f"{name}: paired Wilcoxon vs reference, one pair per held-out family (seed-averaged), Holm-corrected. "
               f"With n families the smallest attainable two-sided p is 2/2^n.", banner)
        written.append(p)
    fr = friedman_ranks(det, "AUROC", True)
    if len(fr):
        p = os.path.join(out_dir, "T5_friedman_auroc"); _write(fr.set_index("method").round(4), p,
            f"{name}: Friedman test and average rank on AUROC over (family, seed) blocks", banner)
        written.append(p)

    # T6 fold info (sizes, meta-val family, chosen hyperparameters)
    p = os.path.join(out_dir, "T6_fold_info"); _write(info.set_index(["held_out", "seed"]), p,
        f"{name}: fold sizes, meta-validation family and hyperparameters chosen on it", banner)
    written.append(p)
    return written
