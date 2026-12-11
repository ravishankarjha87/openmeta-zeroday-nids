# OpenMeta: detecting unseen network attack families under a held-out-family protocol

Code and benchmark for the paper

> **Ravi Shankar Jha and Hemraj Saini.** *Detecting unseen network attack families: open-set scoring with conformal false-alarm control, and what held-out-family evaluation reveals.* Manuscript under review, 2026. Journal, volume and DOI will be added on publication.

Repository: **https://github.com/ravishankarjha87/openmeta-zeroday-nids**

`zdbench` is a leakage-controlled benchmark for zero-day (unseen-family) detection on network flow data, and the reference implementation of **OpenMeta**. OpenMeta is an episodically trained encoder whose novelty score fuses conformal p-values of learned-space and raw-feature nearest-neighbour distances. Its alert threshold is set by a conformal rule on benign validation flows, so the benign false-alarm rate can be fixed in advance.

The repository reproduces every table and figure in the paper:
- held-out-family detection on three datasets;
- pooled statistics over 17 (dataset, family) blocks, with and without NF-UNSW-NB15-v3;
- ablations, few-shot cold start, false-alarm calibration;
- the cross-dataset stress test, the benign-origin test, the NF-UNSW-NB15-v3 shortcut probe and the embedding-collapse check.

---

## Evaluation protocol in brief

- **Cleaning before splitting.** Identifier columns (flow IDs, IPs, ports, timestamps) are dropped. Exact duplicate feature vectors are removed, and vectors with more than one label are dropped as label conflicts. All of this happens before any split.
- **Leave-one-family-out.** Attack labels are mapped to families (DDoS belongs to DoS, for example), and a whole family is held out per fold. Families with fewer than 200 flows after cleaning stay known and are never held out.
- **Class-disjoint meta-validation.** A second family V, rotated with the seed, is removed from training and used only to choose `k` for the kNN scores. Neither the held-out family nor any test flow informs any choice.
- **Known-data splits.** Each known class is split 60/20/20 into train, validation and test. The validation split is halved per class:
  - `val_fit` calibrates fused scores and serves as the known side of the `k` selection;
  - `val_thr` sets every method's threshold.
- **Conformal thresholds.** For a target α (1% and 5%), the threshold is the ⌈(n+1)(1−α)⌉-th smallest score of the benign flows in `val_thr`. The same rule is applied to every method. The realised benign false-alarm rate is reported overall and on benign traffic from the held-out family's own capture day.
- **Seeds.** 5 seeds per fold, giving 17 blocks and 85 runs over the three main datasets.
- **Design history.** OpenMeta's design and defaults (`configs/base.yaml`, block `models.openmeta`) were developed mainly on NSL-KDD (`configs/dev/`). NF-CICIDS2018-v3 was also used while developing the earlier detectors, and the decision to remove the final ReLU before the embedding was informed by ProtoNet's flat few-shot results on NF-CICIDS2018-v3. CIC-IDS2017 was run once with fixed settings and is the untouched confirmation dataset. Per fold only `k` is chosen, on family V.

---

## Repository layout

```
configs/
  base.yaml                 shared settings, model hyperparameters, method lists
  cicids2017.yaml           CIC-IDS2017 (corrected, Engelen et al.)       -> 4 held-out families
  nf_cicids2018_v3.yaml     NF-CICIDS2018-v3                               -> 5 held-out families
  nf_unsw_nb15_v3.yaml      NF-UNSW-NB15-v3                                -> 8 held-out families
  netflow_cross.yaml        cross-dataset stress test (NF-CIC18 <-> NF-UNSW)
  unsw_nb15.yaml            original UNSW-NB15 CSVs (supplementary; not in the paper)
  smoke_*.yaml              tiny configs for a quick end-to-end check
  dev/                      NSL-KDD development configs (main design work)
scripts/
  download.sh               fetches CIC-IDS2017 (corrected); prints instructions for the rest
  netflow_to_parquet.py     converts a multi-GB NetFlow CSV into a stratified parquet once
  make_synthetic.py         synthetic data for the smoke tests (no real data needed)
  collapse_check.py         embedding-collapse check (dead dimensions, effective rank)
  add_baselines.py          adds Deep SVDD and OpenMax to finished runs (reviewer point C4)
zdbench/
  data.py, preprocess.py, splits.py   loading, cleaning, family mapping, splits
  detectors.py, nets.py               baselines and neural models
  openmeta.py                         OpenMeta: episodic training, conformal fusion, thresholds
  metrics.py, fewshot.py              detection metrics (AUROC, TPR@1%FPR, conformal DR/FAR), few-shot
  run.py                              main leave-one-family-out benchmark
  tables.py, stats.py                 per-dataset tables and tests
  pooled_stats.py                     Wilcoxon/Holm and Friedman/Nemenyi over pooled blocks
  crossdataset.py                     train on one NetFlow dataset, test on the other
  origin_test.py                      can benign flows of two captures or days be told apart?
  shortcut_probe.py                   single-feature, shallow-tree and feature-removal probes
  paper_figures.py                    all paper figures (PDF + PNG)
environment.yml, requirements.txt
```

---

## Setup

Tested on Linux with Python 3.12, PyTorch ≥ 2.2 and an NVIDIA GPU. CPU works but is slow for the neural models.

```bash
micromamba create -n anchor -f environment.yml
micromamba activate anchor
# GPU build of PyTorch (adjust the CUDA version to your driver):
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

Or, with plain pip: `pip install -r requirements.txt`.

If many CPU threads oversubscribe on a large machine, limit them:

```bash
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
```

---

## Data

The raw datasets are **not redistributed** here; download them from their original sources.

```bash
bash scripts/download.sh
```

`download.sh` downloads and checks the corrected CIC-IDS2017 into `data/cicids2017_engelen/`. It then prints instructions for the datasets that must be fetched by hand.

| Dataset | Source | Place as |
|---|---|---|
| CIC-IDS2017, corrected (Engelen, Rimmer & Joosen, 2021) | https://intrusion-detection.distrinet-research.be/WTMC2021/ (fetched by `download.sh`) | `data/cicids2017_engelen/*.csv` |
| NF-CICIDS2018-v3 | University of Queensland NetFlow datasets: https://staff.itee.uq.edu.au/marius/NIDS_datasets/ | CSV anywhere, then convert (below) |
| NF-UNSW-NB15-v3 | same page | CSV anywhere, then convert (below) |
| UNSW-NB15 (supplementary) | https://research.unsw.edu.au/projects/unsw-nb15-dataset | `data/unsw_nb15/` |

Convert each NetFlow v3 CSV once into a stratified parquet, with up to 1,000,000 benign flows and 200,000 flows per attack label. IPs, ports and timestamps are dropped after a capture-day column is derived.

```bash
mkdir -p data/netflow
python scripts/netflow_to_parquet.py /path/to/NF-CICIDS2018-v3.csv data/netflow/NF-CICIDS2018-v3.parquet
python scripts/netflow_to_parquet.py /path/to/NF-UNSW-NB15-v3.csv  data/netflow/NF-UNSW-NB15-v3.parquet
```

The configs expect exactly these paths (`data.path` in each YAML).

---

## Quick check without real data

```bash
python scripts/make_synthetic.py
python -m zdbench.run --config configs/smoke_cicids2017.yaml
python -m zdbench.run --config configs/smoke_nf_cicids2018_v3.yaml
```

Output goes to `results_smoke/`, and every table carries a SMOKE banner. The numbers are meaningless; this only checks that the pipeline runs.

---

## Reproducing the paper

Run all commands from the repository root. Runs are resumable: a fold whose JSON already exists is skipped unless it lacks a method listed in the config. Pass `--force` to recompute.

### 1. Main held-out-family runs (Tables 3–5, 9 and Figure 1)

```bash
python -m zdbench.run --config configs/cicids2017.yaml       --out results_v3
python -m zdbench.run --config configs/nf_cicids2018_v3.yaml --out results_v3
python -m zdbench.run --config configs/nf_unsw_nb15_v3.yaml  --out results_v3
```

Each writes one JSON per (family, seed) to `results_v3/<name>/runs/` and tables to `results_v3/<name>/tables/`:
- `T1_detection_summary`: AUROC, TPR@1%FPR, FPR@95TPR, conformal DR and realised FAR;
- `T2_auroc_per_family`, `T2b_sameday_benign_FAR_per_family`;
- `T3_fewshot`;
- `T4_wilcoxon`, `T4b_wilcoxon_family_level`, `T5_friedman_auroc`;
- `T6_fold_info`.

Every table is written as `.csv`, `.md` and `.tex`.

For reference, our runs took about 0.6 h (CIC-IDS2017, 20 runs), 0.8 h (NF-CICIDS2018-v3, 25 runs) and 1.2 h (NF-UNSW-NB15-v3, 40 runs) of summed per-run time on one GPU. Rebuild the tables from existing runs with `--tables-only`.

### 1b. Deep SVDD and OpenMax (added to the finished runs)

The two baselines were added after the main runs, without recomputing the other methods. For each run file the script rebuilds the fold from its seed and checks that the stored kNN-raw and MSP scores are reproduced, and only then appends the new rows (all 85 runs passed). The run folders are backed up once to `runs_backup_before_add_baselines/` (not committed). The settings (`models.deepsvdd`, `models.openmax` in `configs/base.yaml`) were fixed before the runs and not tuned.

```bash
python scripts/add_baselines.py --results results_v3 \
    --datasets cicids2017_engelen nf_cicids2018_v3 nf_unsw_nb15_v3 --methods DeepSVDD OpenMax
```

The committed run files already contain these rows; the log is `results_v3/add_baselines_log.txt`.

### 2. Pooled statistics over 17 blocks (Tables 6–7, Figures 2–5)

```bash
R="results_v3/cicids2017_engelen/runs results_v3/nf_cicids2018_v3/runs results_v3/nf_unsw_nb15_v3/runs"

python -m zdbench.pooled_stats --proposed OpenMeta --out results_v3/pooled_main --runs $R \
  --methods OpenMeta Autoencoder Mahalanobis kNN kNN-raw "Fusion(AE+kNN-raw)" ProtoNet MSP-RF DeepSVDD OpenMax

python -m zdbench.pooled_stats --proposed OpenMeta --out results_v3/pooled_ablation --runs $R \
  --methods OpenMeta OpenMeta-noPU OpenMeta-ReLU OpenMeta-noRec OpenMeta-kNN kNN-raw ProtoNet-noReLU ProtoNet

python -m zdbench.pooled_stats --proposed OpenMeta --out results_v3/pooled_all --runs $R
```

Outputs:
- `P1_per_dataset_means`;
- `P2_wilcoxon_<metric>`: Δ, bootstrap 95% CI, W/L, Holm p, rank-biserial;
- `P3_friedman_<metric>`: average ranks, Nemenyi CD;
- `P4_far_control`.

### 3. Sensitivity analysis without NF-UNSW-NB15-v3 (Table 11, Section 7.8)

```bash
R9="results_v3/cicids2017_engelen/runs results_v3/nf_cicids2018_v3/runs"

python -m zdbench.pooled_stats --proposed OpenMeta --out results_v3/pooled_9blocks_no_unsw/pooled_main --runs $R9 \
  --methods OpenMeta Autoencoder Mahalanobis kNN kNN-raw "Fusion(AE+kNN-raw)" ProtoNet MSP-RF DeepSVDD OpenMax

python -m zdbench.pooled_stats --proposed OpenMeta --out results_v3/pooled_9blocks_no_unsw/pooled_ablation --runs $R9 \
  --methods OpenMeta OpenMeta-noPU OpenMeta-ReLU OpenMeta-noRec OpenMeta-kNN kNN-raw ProtoNet-noReLU ProtoNet

python -m zdbench.pooled_stats --proposed OpenMeta --out results_v3/pooled_9blocks_no_unsw/pooled_all --runs $R9
```

### 4. Cross-dataset stress test (Table 10, Figure 7)

```bash
python -m zdbench.crossdataset --config configs/netflow_cross.yaml
```

Trains on one NetFlow dataset and tests on the other, in both directions, with 5 seeds each. Outputs `results/netflow_cross/runs/*.json` and `results/netflow_cross/tables/T8_cross_dataset.{csv,md}`, including the origin AUROC (source benign vs target benign).

### 5. Benign-origin test (capture-day confound)

```bash
python -m zdbench.origin_test --config configs/cicids2017.yaml
python -m zdbench.origin_test --config configs/nf_cicids2018_v3.yaml
```

A random forest tries to tell benign flows of two capture days apart; AUROC near 0.5 means the days are comparable. Outputs go to `results/<name>/tables/T7_origin_benign_days.{csv,md}`.

### 6. Shortcut probe (Section 7.7)

```bash
python -m zdbench.shortcut_probe --config configs/nf_unsw_nb15_v3.yaml  --out results_v3
python -m zdbench.shortcut_probe --config configs/nf_cicids2018_v3.yaml --out results_v3
```

The probe has four parts:
- **S1:** single-feature AUROC per family;
- **S2:** depth-1 to depth-3 trees with their rules;
- **S3:** greedy removal of the most important random-forest features;
- **S4:** held-out-family random forest with and without the shortcut features.

The report goes to `results_v3/shortcut_<name>/shortcut_report.md`.

### 7. Embedding-collapse check (Table 8)

```bash
python scripts/collapse_check.py --configs configs/cicids2017.yaml \
    configs/nf_cicids2018_v3.yaml configs/nf_unsw_nb15_v3.yaml --seed 0
```

Output: `results_v3/collapse_check/collapse_check.csv`, `collapse_summary.csv` and `log.txt`. This step retrains OpenMeta, OpenMeta-ReLU, ProtoNet and ProtoNet-noReLU with seed 0 on all 17 folds, because the benchmark runs do not store encoders. It then reports per fold the fraction of dead embedding dimensions, the effective rank and whether all test flows map to one vector.

### 8. Figures (Figures 1–7)

Requires `matplotlib`.

```bash
python -m zdbench.paper_figures --results results_v3 --cross results/netflow_cross/runs --out figures
```

Writes vector PDF plus 600-dpi PNG at IEEE column widths:
- `fig_per_dataset_tpr_auroc`
- `fig_pooled_differences`
- `fig_ablation`
- `fig_cd_tpr1`, `fig_cd_auroc`
- `fig_fewshot`
- `fig_far_calibration`
- `fig_cross_dataset`

---

## Methods implemented

| Group | Methods (names as in configs and tables) |
|---|---|
| Proposed | `OpenMeta` (default: `score: [knn, raw]`) |
| Ablations | `OpenMeta-noPU`, `OpenMeta-noRec`, `OpenMeta-ReLU`, `OpenMeta-kNN`, `kNN-raw`, `ProtoNet-noReLU`; diagnostic scores `OpenMeta-Rec`, `OpenMeta-Maha` |
| Classifier-based | `MSP-RF`, `MSP`, `Energy`, `OpenMax` |
| Feature-space | `Mahalanobis`, `kNN`, `kNN-raw` |
| One-class | `IsolationForest`, `OCSVM`, `Autoencoder`, `DeepSVDD` |
| Score fusion | `Fusion(AE+Maha)`, `Fusion(AE+kNN-raw)` |
| Earlier meta-learning | `ProtoNet`, `Siamese` |
| Few-shot | `OpenMeta`, `OpenMeta-1NN`, `ProtoNet`, `ProtoNet-noReLU`, `Siamese-kNN`, `SimpleShot`, `kNN-raw`, `LogReg-raw` |

All hyperparameters are in `configs/base.yaml`.

---

## Notes on interpreting results

- **NF-UNSW-NB15-v3 has a capture-level benign-versus-attack shortcut.** The minimum IP packet length alone separates benign traffic from every attack family. Results on that dataset say little about distinguishing new attack families from known ones. The paper reports every pooled result with and without it.
- **The conformal guarantee assumes exchangeable benign traffic.** It holds within a capture (including same-day benign) but fails across networks (Table 10, Figure 4).
- **The NetFlow datasets are subsampled once** by `netflow_to_parquet.py` (seed 0). Different caps change the absolute numbers.

---

Please also cite the datasets you use: Engelen et al. (2021) for the corrected CIC-IDS2017; Sarhan et al. (2021, 2022) for the NetFlow datasets; Moustafa & Slay (2015) for UNSW-NB15.

## License

MIT. See `LICENSE`. The datasets keep their original licences and terms of use.

## Contact

Ravi Shankar Jha, DIT University: ravishankarjha87@gmail.com. Issues and pull requests are welcome.
