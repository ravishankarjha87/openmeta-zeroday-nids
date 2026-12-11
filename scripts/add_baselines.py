"""Add baselines to finished benchmark runs without recomputing the other methods
(reviewer point C4: Deep SVDD and OpenMax).

For every existing run file results_v3/<name>/runs/<family>__seed<s>.json this script
rebuilds the fold exactly as zdbench.run.run_one does (same make_fold, preprocessing,
val split and seed), fits only the requested new methods plus two reference methods,
and checks the reference methods against the stored values before writing anything:

  kNN-raw  deterministic given the fold -> AUROC must match to 1e-6
  MSP      retrains the shared MLP that OpenMax sits on -> AUROC must match to --msp-tol
           (GPU kernels are not bit-deterministic)

A run whose check fails is reported and left unchanged. Passing runs get the new
detection rows appended (existing rows are never modified). The run folders are
backed up once to runs_backup_before_add_baselines/ before the first write.

Run from benchmark/:
    python scripts/add_baselines.py --results results_v3 \
        --datasets cicids2017_engelen nf_cicids2018_v3 nf_unsw_nb15_v3 --methods DeepSVDD OpenMax
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import os
import shutil
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from zdbench import data as D  # noqa: E402
from zdbench import nets  # noqa: E402
from zdbench.detectors import DetectorSuite  # noqa: E402
from zdbench.metrics import detection_metrics  # noqa: E402
from zdbench.preprocess import Preprocessor  # noqa: E402
from zdbench.run import load_cfg, split_val  # noqa: E402
from zdbench.splits import make_fold  # noqa: E402

REFS = ["kNN-raw", "MSP"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results_v3")
    ap.add_argument("--datasets", nargs="+", required=True)
    ap.add_argument("--methods", nargs="+", default=["DeepSVDD", "OpenMax"])
    ap.add_argument("--families", nargs="*")
    ap.add_argument("--seeds", type=int, nargs="*")
    ap.add_argument("--msp-tol", type=float, default=0.01)
    ap.add_argument("--dry-run", action="store_true", help="check and print, write nothing")
    a = ap.parse_args(argv)
    logf = open(os.path.join(a.results, "add_baselines_log.txt"), "a")

    def log(msg):
        print(msg, flush=True)
        logf.write(msg + "\n"); logf.flush()

    log(f"zdbench v3 | add_baselines {a.methods} | {time.strftime('%Y-%m-%d %H:%M:%S')} "
        f"| torch device {nets.device()} | dry_run={a.dry_run}")
    base = load_cfg(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "configs", "base.yaml"))
    failed = []
    for name in a.datasets:
        out = os.path.join(a.results, name)
        cfg = load_cfg(os.path.join(out, "config_used.yaml"))     # the exact config of the runs
        # model settings of the new methods come from base.yaml (frozen before these runs)
        for k in ("deepsvdd", "openmax"):
            cfg["models"][k] = base["models"].get(k, {})
        run_dir = os.path.join(out, "runs")
        bak = os.path.join(out, "runs_backup_before_add_baselines")
        if not a.dry_run and not os.path.exists(bak):
            shutil.copytree(run_dir, bak)
            log(f"backup: {bak}")
        df, _, cats = D.load_cached(cfg, cfg.get("cache_dir", "cache"))
        lab, fam, day = df["label"].to_numpy(), df["family"].to_numpy(), df["day"].to_numpy()
        for fn in sorted(glob.glob(os.path.join(run_dir, "*.json"))):
            r = json.load(open(fn))
            F, s = r["held_out"], r["seed"]
            if (a.families and F not in a.families) or (a.seeds is not None and s not in a.seeds):
                continue
            have = {d["method"] for d in r["detection"]}
            todo = [m for m in a.methods if m not in have]
            if not todo:
                log(f"[skip] {name} {F} seed {s}: already has {a.methods}")
                continue
            t0 = time.time()
            fold = make_fold(df, F, s, cfg)
            pre = Preprocessor(cats, cfg["preprocess"]["log_transform"], cfg["preprocess"]["max_categories"],
                               cfg["preprocess"]["clip"]).fit(df.iloc[fold.train_idx])
            X = lambda idx: pre.transform(df.iloc[idx])
            vfit_idx, vthr_idx = split_val(fold.val_idx, lab, s)
            Xtr, Xvf, Xva, Xte, Xnv = (X(fold.train_idx), X(vfit_idx), X(vthr_idx), X(fold.test_idx),
                                       X(fold.novel_idx))
            Xmv = X(fold.metaval_idx) if len(fold.metaval_idx) else None
            classes = sorted(np.unique(lab[fold.train_idx]))
            cmap = {c: i for i, c in enumerate(classes)}
            ytr = np.array([cmap[c] for c in lab[fold.train_idx]], dtype=np.int64)
            c2 = copy.deepcopy(cfg)
            c2["detection"]["methods"] = REFS + todo
            c2["fewshot"]["enabled"] = False
            suite = DetectorSuite(c2, s).fit(Xtr, ytr, Xmv=Xmv, Xval=Xvf, benign_id=cmap.get(D.BENIGN))
            va_benign = fam[vthr_idx] == D.BENIGN
            te_benign = fam[fold.test_idx] == D.BENIGN
            novel_days = set(np.unique(day[fold.novel_idx])) - {"NA"}
            te_sameday = te_benign & np.isin(day[fold.test_idx], list(novel_days))
            rows = {}
            for m, f in suite.scorers.items():
                ts = time.time()
                sv, sk, sn = f(Xva), f(Xte), f(Xnv)
                x = detection_metrics(sv, sk, sn, te_benign, te_sameday, cfg["detection"]["alpha"],
                                      val_is_benign=va_benign,
                                      alphas=cfg["detection"].get("conformal_alphas", [0.01, 0.05]))
                x.update(method=m, score_time_s=time.time() - ts, fit_time_s=suite.fit_time.get(m, np.nan))
                rows[m] = x
            stored = {d["method"]: d for d in r["detection"]}
            dk = abs(rows["kNN-raw"]["AUROC"] - stored["kNN-raw"]["AUROC"])
            dm = abs(rows["MSP"]["AUROC"] - stored["MSP"]["AUROC"])
            ok = dk <= 1e-6 and dm <= a.msp_tol and r["fold_info"]["n_features"] == Xtr.shape[1]
            new = "  ".join(f"{m} AUROC={rows[m]['AUROC']:.3f} cf5_DR={rows[m].get('cf5_DR', np.nan):.3f}"
                            for m in todo)
            log(f"{'[ok]  ' if ok else '[FAIL]'} {name} {F} seed {s}: |dAUROC| kNN-raw={dk:.1e} "
                f"MSP={dm:.1e} | {new} | {time.time() - t0:.0f}s")
            if not ok:
                failed.append((name, F, s))
                continue
            if not a.dry_run:
                r["detection"].extend(rows[m] for m in todo)
                r.setdefault("added_later", {})[",".join(todo)] = time.strftime("%Y-%m-%d") + \
                    " by scripts/add_baselines.py (fold rebuilt and checked against kNN-raw/MSP)"
                json.dump(r, open(fn + ".tmp", "w"), indent=1, default=float)
                os.replace(fn + ".tmp", fn)
    log(f"finished; failed checks: {failed if failed else 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
