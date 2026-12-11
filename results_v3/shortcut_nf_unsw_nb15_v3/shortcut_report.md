# Shortcut probe: nf_unsw_nb15_v3

30000 benign flows, 20947 attack flows (9 families, ≤3000 each), 44 numeric features.

## S1 Single-feature separability (sorted by worst-case family AUROC)

A feature with min_family_AUROC near 1 separates benign from *every* attack family on its own.

| feature                   |   AUROC_all |   min_family_AUROC | direction         |   attack_values_unseen_in_benign |   benign_median |   attack_median |
|:--------------------------|------------:|-------------------:|:------------------|---------------------------------:|----------------:|----------------:|
| MIN_IP_PKT_LEN            |       0.995 |              0.987 | lower in attacks  |                            0.058 |          52.000 |          40.000 |
| SHORTEST_FLOW_PKT         |       0.990 |              0.962 | lower in attacks  |                            0.072 |          52.000 |          40.000 |
| SERVER_TCP_FLAGS          |       0.956 |              0.953 | lower in attacks  |                            0.000 |          27.000 |          19.000 |
| SRC_TO_DST_IAT_AVG        |       0.892 |              0.867 | higher in attacks |                            0.059 |           7.000 |          74.000 |
| SRC_TO_DST_SECOND_BYTES   |       0.927 |              0.844 | lower in attacks  |                            0.939 |          23.856 |           0.607 |
| DST_TO_SRC_AVG_THROUGHPUT |       0.927 |              0.844 | lower in attacks  |                            0.826 |      188524.000 |        4843.000 |
| NUM_PKTS_UP_TO_128_BYTES  |       0.877 |              0.833 | lower in attacks  |                            0.002 |          67.000 |          16.000 |
| RETRANSMITTED_OUT_PKTS    |       0.887 |              0.794 | lower in attacks  |                            0.013 |          10.000 |           0.000 |
| SRC_TO_DST_IAT_STDDEV     |       0.834 |              0.787 | higher in attacks |                            0.053 |          15.000 |         113.000 |
| OUT_PKTS                  |       0.884 |              0.780 | lower in attacks  |                            0.010 |          40.000 |           8.000 |
| DST_TO_SRC_SECOND_BYTES   |       0.830 |              0.778 | lower in attacks  |                            0.966 |          13.371 |           1.110 |
| SRC_TO_DST_AVG_THROUGHPUT |       0.830 |              0.777 | lower in attacks  |                            0.764 |      106287.500 |        8864.000 |
| IN_PKTS                   |       0.833 |              0.774 | lower in attacks  |                            0.006 |          42.000 |          10.000 |
| OUT_BYTES                 |       0.878 |              0.761 | lower in attacks  |                            0.704 |        4312.000 |         336.000 |
| RETRANSMITTED_IN_PKTS     |       0.802 |              0.746 | lower in attacks  |                            0.011 |           7.000 |           2.000 |

## S2 Shallow decision trees (benign vs attack, 5-fold CV AUROC)

- depth 1: AUROC = 0.9973
- depth 2: AUROC = 0.9990
- depth 3: AUROC = 0.9990

Depth-3 rules (class 1 = attack):
```
|--- MIN_IP_PKT_LEN <= 50.000
|   |--- SRC_TO_DST_IAT_MIN <= 0.500
|   |   |--- SERVER_TCP_FLAGS <= 23.500
|   |   |   |--- class: 1
|   |   |--- SERVER_TCP_FLAGS >  23.500
|   |   |   |--- class: 1
|   |--- SRC_TO_DST_IAT_MIN >  0.500
|   |   |--- DURATION_IN <= 77888.500
|   |   |   |--- class: 1
|   |   |--- DURATION_IN >  77888.500
|   |   |   |--- class: 0
|--- MIN_IP_PKT_LEN >  50.000
|   |--- NUM_PKTS_UP_TO_128_BYTES <= 2.500
|   |   |--- FLOW_DURATION_MILLISECONDS <= 9.500
|   |   |   |--- class: 0
|   |   |--- FLOW_DURATION_MILLISECONDS >  9.500
|   |   |   |--- class: 1
|   |--- NUM_PKTS_UP_TO_128_BYTES >  2.500
|   |   |--- OUT_PKTS <= 2.500
|   |   |   |--- class: 1
|   |   |--- OUT_PKTS >  2.500
|   |   |   |--- class: 0

```

## S3 Greedy feature removal (RF benign vs attack, 5-fold CV)

If AUROC stays near 1 after many removals, the separation is spread over many features (a capture-level difference), not one leaky column.

| removed_so_far                                                                                                                                                                        |   RF_AUROC | next_most_important       |
|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------:|:--------------------------|
| (none)                                                                                                                                                                                |     1.0000 | SHORTEST_FLOW_PKT         |
| SHORTEST_FLOW_PKT                                                                                                                                                                     |     1.0000 | MIN_IP_PKT_LEN            |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN                                                                                                                                                     |     1.0000 | SERVER_TCP_FLAGS          |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS                                                                                                                                   |     1.0000 | TCP_FLAGS                 |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, TCP_FLAGS                                                                                                                        |     0.9999 | TCP_WIN_MAX_OUT           |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, TCP_FLAGS, TCP_WIN_MAX_OUT                                                                                                       |     1.0000 | TCP_WIN_MAX_IN            |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, TCP_FLAGS, TCP_WIN_MAX_OUT, TCP_WIN_MAX_IN                                                                                       |     1.0000 | DST_TO_SRC_AVG_THROUGHPUT |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, TCP_FLAGS, TCP_WIN_MAX_OUT, TCP_WIN_MAX_IN, DST_TO_SRC_AVG_THROUGHPUT                                                            |     1.0000 | SRC_TO_DST_SECOND_BYTES   |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, TCP_FLAGS, TCP_WIN_MAX_OUT, TCP_WIN_MAX_IN, DST_TO_SRC_AVG_THROUGHPUT, SRC_TO_DST_SECOND_BYTES                                   |     1.0000 | RETRANSMITTED_OUT_PKTS    |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, TCP_FLAGS, TCP_WIN_MAX_OUT, TCP_WIN_MAX_IN, DST_TO_SRC_AVG_THROUGHPUT, SRC_TO_DST_SECOND_BYTES, RETRANSMITTED_OUT_PKTS           |     1.0000 | OUT_PKTS                  |
| SHORTEST_FLOW_PKT, MIN_IP_PKT_LEN, SERVER_TCP_FLAGS, TCP_FLAGS, TCP_WIN_MAX_OUT, TCP_WIN_MAX_IN, DST_TO_SRC_AVG_THROUGHPUT, SRC_TO_DST_SECOND_BYTES, RETRANSMITTED_OUT_PKTS, OUT_PKTS |     1.0000 | OUT_BYTES                 |

## S4 Held-out family vs unseen benign (RF trained on benign + other families)

Shortcut features removed in the second column: ['SHORTEST_FLOW_PKT', 'MIN_IP_PKT_LEN', 'SERVER_TCP_FLAGS', 'TCP_FLAGS', 'TCP_WIN_MAX_OUT', 'TCP_WIN_MAX_IN', 'DST_TO_SRC_AVG_THROUGHPUT', 'SRC_TO_DST_SECOND_BYTES', 'RETRANSMITTED_OUT_PKTS', 'OUT_PKTS']

| held_out       |   AUROC_all_features |   AUROC_without_10_shortcut |
|:---------------|---------------------:|----------------------------:|
| Analysis       |               0.9999 |                      0.9999 |
| Backdoor       |               0.9999 |                      0.9999 |
| DoS            |               0.9999 |                      0.9998 |
| Exploits       |               0.9998 |                      0.9999 |
| Fuzzers        |               0.9999 |                      1.0000 |
| Generic        |               0.9999 |                      0.9998 |
| Reconnaissance |               0.9999 |                      1.0000 |
| Shellcode      |               0.9998 |                      1.0000 |
| Worms          |               0.9999 |                      0.9999 |

