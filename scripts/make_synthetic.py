"""Write SYNTHETIC smoke-test CSVs with the exact file names, column headers and
label strings of corrected CIC-IDS2017 and UNSW-NB15.

These files exist only to test the code path end to end (parsing, cleaning,
splitting, every model, tables). The values are random draws. Nothing computed
on them is a result, and smoke tables are stamped as such.

    python scripts/make_synthetic.py --out data_synthetic
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

CIC_COLS = ["Flow ID", "Src IP", "Src Port", "Dst IP", "Dst Port", "Protocol", "Timestamp",
            "Flow Duration", "Total Fwd Packet", "Total Bwd packets", "Total Length of Fwd Packet",
            "Total Length of Bwd Packet", "Fwd Packet Length Max", "Fwd Packet Length Min",
            "Fwd Packet Length Mean", "Fwd Packet Length Std", "Bwd Packet Length Max",
            "Bwd Packet Length Min", "Bwd Packet Length Mean", "Bwd Packet Length Std", "Flow Bytes/s",
            "Flow Packets/s", "Flow IAT Mean", "Flow IAT Std", "Flow IAT Max", "Flow IAT Min",
            "Fwd IAT Total", "Fwd IAT Mean", "Fwd IAT Std", "Fwd IAT Max", "Fwd IAT Min", "Bwd IAT Total",
            "Bwd IAT Mean", "Bwd IAT Std", "Bwd IAT Max", "Bwd IAT Min", "Fwd PSH Flags", "Bwd PSH Flags",
            "Fwd URG Flags", "Bwd URG Flags", "Fwd Header Length", "Bwd Header Length", "Fwd Packets/s",
            "Bwd Packets/s", "Packet Length Min", "Packet Length Max", "Packet Length Mean",
            "Packet Length Std", "Packet Length Variance", "FIN Flag Count", "SYN Flag Count",
            "RST Flag Count", "PSH Flag Count", "ACK Flag Count", "URG Flag Count", "CWR Flag Count",
            "ECE Flag Count", "Down/Up Ratio", "Average Packet Size", "Fwd Segment Size Avg",
            "Bwd Segment Size Avg", "Fwd Bytes/Bulk Avg", "Fwd Packet/Bulk Avg", "Fwd Bulk Rate Avg",
            "Bwd Bytes/Bulk Avg", "Bwd Packet/Bulk Avg", "Bwd Bulk Rate Avg", "Subflow Fwd Packets",
            "Subflow Fwd Bytes", "Subflow Bwd Packets", "Subflow Bwd Bytes", "FWD Init Win Bytes",
            "Bwd Init Win Bytes", "Fwd Act Data Pkts", "Fwd Seg Size Min", "Active Mean", "Active Std",
            "Active Max", "Active Min", "Idle Mean", "Idle Std", "Idle Max", "Idle Min", "Label"]
CIC_DAYS = {
    "Monday": {"BENIGN": 6000},
    "Tuesday": {"BENIGN": 4000, "FTP-Patator": 700, "FTP-Patator - Attempted": 40, "SSH-Patator": 600},
    "Wednesday": {"BENIGN": 4000, "DoS Hulk": 1500, "DoS GoldenEye": 400, "DoS slowloris": 300,
                  "DoS Slowhttptest": 300, "DoS Hulk - Attempted": 60, "Heartbleed": 11},
    "Thursday": {"BENIGN": 4000, "Web Attack - Brute Force": 150, "Web Attack - XSS": 120,
                 "Web Attack - Sql Injection": 30, "Infiltration": 60, "Infiltration - Attempted": 20},
    "Friday": {"BENIGN": 4000, "Bot": 400, "Bot - Attempted": 50, "PortScan": 1500, "DDoS": 1500},
}
CIC_FAM = {"DoS": ["DoS Hulk", "DoS GoldenEye", "DoS slowloris", "DoS Slowhttptest", "DDoS"],
           "BruteForce": ["FTP-Patator", "SSH-Patator"],
           "WebAttack": ["Web Attack - Brute Force", "Web Attack - XSS", "Web Attack - Sql Injection"]}

UNSW_COLS = ["id", "dur", "proto", "service", "state", "spkts", "dpkts", "sbytes", "dbytes", "rate",
             "sttl", "dttl", "sload", "dload", "sloss", "dloss", "sinpkt", "dinpkt", "sjit", "djit",
             "swin", "stcpb", "dtcpb", "dwin", "tcprtt", "synack", "ackdat", "smean", "dmean",
             "trans_depth", "response_body_len", "ct_srv_src", "ct_state_ttl", "ct_dst_ltm",
             "ct_src_dport_ltm", "ct_dst_sport_ltm", "ct_dst_src_ltm", "is_ftp_login", "ct_ftp_cmd",
             "ct_flw_http_mthd", "ct_src_ltm", "ct_srv_dst", "is_sm_ips_ports", "attack_cat", "label"]
UNSW_N = {"Normal": 9000, "Generic": 1500, "Exploits": 1500, "Fuzzers": 1200, "DoS": 800,
          "Reconnaissance": 700, "Analysis": 300, "Backdoor": 300, "Shellcode": 250, "Worms": 60}


def _block(rng, n, d, center, shift_scale, dup_frac):
    x = np.exp(rng.normal(center, 1.0, size=(n, d)))           # heavy-tailed, non-negative
    k = int(dup_frac * n)
    if k:
        x[rng.integers(0, n, k)] = x[rng.integers(0, n, k)]   # exact duplicates
    return x


def make_cic(out, rng, scale=1):
    os.makedirs(out, exist_ok=True)
    feat = CIC_COLS[7:-1]
    d = len(feat)
    fam_of = {m: f for f, ms in CIC_FAM.items() for m in ms}
    centers = {}
    for day, labs in CIC_DAYS.items():
        rows = []
        for lab, n in labs.items():
            base = lab.replace(" - Attempted", "")
            fam = fam_of.get(base, base)
            if fam not in centers:
                centers[fam] = rng.normal(2.0, 0.6, size=d)
            c = centers[fam].copy()
            if fam != "BENIGN":
                c += rng.normal(0, 0.15, size=d)                # sub-class variation inside a family
            else:
                c += rng.normal(0, 0.05, size=d)                # mild day-to-day benign drift
            n = int(n * scale)
            x = _block(rng, n, d, c, 1.0, 0.15)
            df = pd.DataFrame(x, columns=feat)
            df.insert(0, "Timestamp", f"2017-07-0{list(CIC_DAYS).index(day) + 3} 10:00:00")
            df.insert(0, "Protocol", rng.choice([6, 17], n))
            df.insert(0, "Dst Port", rng.integers(1, 65535, n))
            df.insert(0, "Dst IP", "192.168.10.50")
            df.insert(0, "Src Port", rng.integers(1024, 65535, n))
            df.insert(0, "Src IP", "172.16.0.1")
            df.insert(0, "Flow ID", "x")
            df["Label"] = lab
            rows.append(df)
        df = pd.concat(rows, ignore_index=True)
        df.loc[rng.integers(0, len(df), 5), "Flow Bytes/s"] = np.inf   # like the real files
        df.loc[rng.integers(0, len(df), 5), "Flow Packets/s"] = np.nan
        df.insert(0, "id", np.arange(len(df)))
        df.to_csv(os.path.join(out, f"{day}-WorkingHours.csv"), index=False)


def make_unsw(out, rng):
    os.makedirs(out, exist_ok=True)
    num = [c for c in UNSW_COLS if c not in ("id", "proto", "service", "state", "attack_cat", "label")]
    parts = []
    for lab, n in UNSW_N.items():
        c = rng.normal(2.0, 0.6, size=len(num))
        x = _block(rng, n, len(num), c, 1.0, 0.3)
        df = pd.DataFrame(x, columns=num)
        df["proto"] = rng.choice(["tcp", "udp", "unas", "arp"], n, p=rng.dirichlet(np.ones(4)))
        df["service"] = rng.choice(["-", "http", "dns", "ftp"], n, p=rng.dirichlet(np.ones(4)))
        df["state"] = rng.choice(["FIN", "INT", "CON", "REQ"], n, p=rng.dirichlet(np.ones(4)))
        df["attack_cat"] = lab
        df["label"] = int(lab != "Normal")
        parts.append(df)
    df = pd.concat(parts, ignore_index=True).sample(frac=1, random_state=0)
    df.insert(0, "id", np.arange(len(df)) + 1)
    df = df[UNSW_COLS]
    h = len(df) * 2 // 3
    df.iloc[:h].to_csv(os.path.join(out, "UNSW_NB15_training-set.csv"), index=False)
    df.iloc[h:].to_csv(os.path.join(out, "UNSW_NB15_testing-set.csv"), index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data_synthetic")
    ap.add_argument("--scale", type=float, default=1.0, help="multiply CIC row counts (timing tests)")
    a = ap.parse_args()
    rng = np.random.default_rng(12345)
    make_cic(os.path.join(a.out, "cicids2017_engelen"), rng, a.scale)
    make_unsw(os.path.join(a.out, "unsw_nb15"), rng)
    print("synthetic smoke-test CSVs written to", a.out)


NF_COLS = ["IPV4_SRC_ADDR", "L4_SRC_PORT", "IPV4_DST_ADDR", "L4_DST_PORT", "PROTOCOL", "L7_PROTO",
           "IN_BYTES", "IN_PKTS", "OUT_BYTES", "OUT_PKTS", "TCP_FLAGS", "CLIENT_TCP_FLAGS",
           "SERVER_TCP_FLAGS", "FLOW_DURATION_MILLISECONDS", "DURATION_IN", "DURATION_OUT", "MIN_TTL",
           "MAX_TTL", "LONGEST_FLOW_PKT", "SHORTEST_FLOW_PKT", "MIN_IP_PKT_LEN", "MAX_IP_PKT_LEN",
           "SRC_TO_DST_SECOND_BYTES", "DST_TO_SRC_SECOND_BYTES", "RETRANSMITTED_IN_BYTES",
           "RETRANSMITTED_IN_PKTS", "RETRANSMITTED_OUT_BYTES", "RETRANSMITTED_OUT_PKTS",
           "SRC_TO_DST_AVG_THROUGHPUT", "DST_TO_SRC_AVG_THROUGHPUT", "NUM_PKTS_UP_TO_128_BYTES",
           "NUM_PKTS_128_TO_256_BYTES", "NUM_PKTS_256_TO_512_BYTES", "NUM_PKTS_512_TO_1024_BYTES",
           "NUM_PKTS_1024_TO_1514_BYTES", "TCP_WIN_MAX_IN", "TCP_WIN_MAX_OUT", "ICMP_TYPE",
           "ICMP_IPV4_TYPE", "DNS_QUERY_ID", "DNS_QUERY_TYPE", "DNS_TTL_ANSWER", "FTP_COMMAND_RET_CODE",
           "Label", "Attack"]


def make_netflow(out, rng):
    os.makedirs(out, exist_ok=True)
    num = NF_COLS[4:-2]
    for name, labs in {"NF-A": {"Benign": 6000, "Exploits": 800, "DoS": 800, "Reconnaissance": 600},
                       "NF-B": {"Benign": 6000, "DDoS": 800, "Brute Force": 600, "Bot": 600}}.items():
        parts = []
        shift = rng.normal(0, 0.3, size=len(num))
        for lab, n in labs.items():
            x = _block(rng, n, len(num), rng.normal(2.0, 0.6, size=len(num)) + shift, 1.0, 0.2)
            df = pd.DataFrame(x, columns=num)
            df.insert(0, "L4_DST_PORT", rng.integers(1, 65535, n)); df.insert(0, "IPV4_DST_ADDR", "10.0.0.2")
            df.insert(0, "L4_SRC_PORT", rng.integers(1, 65535, n)); df.insert(0, "IPV4_SRC_ADDR", "10.0.0.1")
            df["Label"] = int(lab != "Benign"); df["Attack"] = lab
            parts.append(df)
        pd.concat(parts).to_csv(os.path.join(out, f"{name}.csv"), index=False)


NF18_LABELS = {  # label: (rows, capture day index) -- real NF-CICIDS2018-v3 label strings
    "Benign": (18000, None), "DDoS attacks-LOIC-HTTP": (1800, 5), "DoS attacks-Hulk": (1800, 4),
    "DoS attacks-SlowHTTPTest": (600, 4), "FTP-BruteForce": (900, 0), "SSH-Bruteforce": (900, 0),
    "Brute Force -Web": (250, 6), "Brute Force -XSS": (150, 6), "SQL Injection": (100, 7),
    "Bot": (1500, 8), "Infilteration": (1500, 9)}


def make_nf2018(out, rng):
    """Synthetic NF-CICIDS2018-v3 CSV (to be converted with netflow_to_parquet.py)."""
    os.makedirs(out, exist_ok=True)
    num = NF_COLS[4:-2]
    day0 = 1518652800000  # 2018-02-15 00:00 UTC
    parts = []
    for lab, (n, day) in NF18_LABELS.items():
        x = _block(rng, n, len(num), rng.normal(2.0, 0.6, size=len(num)), 1.0, 0.1)
        df = pd.DataFrame(x, columns=num)
        d = rng.integers(0, 10, n) if day is None else np.full(n, day)
        df.insert(0, "L4_DST_PORT", rng.integers(1, 65535, n)); df.insert(0, "IPV4_DST_ADDR", "172.31.0.2")
        df.insert(0, "L4_SRC_PORT", rng.integers(1, 65535, n)); df.insert(0, "IPV4_SRC_ADDR", "18.0.0.1")
        df["FLOW_START_MILLISECONDS"] = day0 + d * 86400000 + rng.integers(0, 36000000, n)
        df["FLOW_END_MILLISECONDS"] = df["FLOW_START_MILLISECONDS"] + 1000
        df["Label"] = int(lab != "Benign"); df["Attack"] = lab
        parts.append(df)
    pd.concat(parts).sample(frac=1, random_state=1).to_csv(
        os.path.join(out, "NF-CICIDS2018-v3.csv"), index=False)


if __name__ == "__main__":
    make_netflow(os.path.join(a.out, "netflow"), np.random.default_rng(777))
    make_nf2018(os.path.join(a.out, "netflow"), np.random.default_rng(2018))
    print("synthetic NetFlow smoke files written (convert NF-CICIDS2018-v3.csv with netflow_to_parquet.py)")
