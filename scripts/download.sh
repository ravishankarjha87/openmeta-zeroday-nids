#!/usr/bin/env bash
# Fetch the public datasets into ./data. Run from the benchmark/ folder.
set -euo pipefail
mkdir -p data/cicids2017_engelen data/unsw_nb15 data/netflow

# 1) CIC-IDS2017, corrected by Engelen, Rimmer & Joosen (WTMC 2021). Direct link.
#    sha256 below is the value recorded for dataset.zip in the `idsdata` package
#    metadata (read 2026-10-09); if it differs, check the WTMC2021 page before use.
CIC_URL="https://intrusion-detection.distrinet-research.be/WTMC2021/Dataset/dataset.zip"
CIC_SHA="4d535da19795d85376ae1397d161329e3b06fc47d9a5a68cd9be2cd7ecee0f2a"
if [ ! -f data/cicids2017_engelen/Friday-WorkingHours.csv ]; then
  curl -L --fail -o data/cicids2017_engelen.zip "$CIC_URL"
  echo "$CIC_SHA  data/cicids2017_engelen.zip" | sha256sum -c - || echo "WARNING: sha256 mismatch, see comment above"
  unzip -j -o data/cicids2017_engelen.zip '*.csv' -d data/cicids2017_engelen
fi
ls -la data/cicids2017_engelen

# 2) UNSW-NB15: the official host is a SharePoint folder that needs a browser.
cat <<'MSG'

UNSW-NB15 must be downloaded by hand:
  https://research.unsw.edu.au/projects/unsw-nb15-dataset  ->  "CSV Files"
  Put  UNSW_NB15_training-set.csv  and  UNSW_NB15_testing-set.csv
  (folder "Training and Testing Sets") into  data/unsw_nb15/
  Optional, larger: the raw UNSW-NB15_1.csv .. UNSW-NB15_4.csv; then set
  data.glob to "UNSW-NB15_[1-4].csv" in configs/unsw_nb15.yaml. Do not mix both.

NetFlow v3 sets (NF-CICIDS2018-v3, NF-UNSW-NB15-v3), from the UQ NIDS page:
  https://staff.itee.uq.edu.au/marius/NIDS_datasets/
  Convert each CSV once (stratified sample, capture-day column kept):
    python scripts/netflow_to_parquet.py /path/NF-CICIDS2018-v3.csv data/netflow/NF-CICIDS2018-v3.parquet
    python scripts/netflow_to_parquet.py /path/NF-UNSW-NB15-v3.csv  data/netflow/NF-UNSW-NB15-v3.parquet
MSG
