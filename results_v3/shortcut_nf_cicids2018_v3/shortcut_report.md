# Shortcut probe: nf_cicids2018_v3

30000 benign flows, 12442 attack flows (5 families, ≤3000 each), 44 numeric features.

## S1 Single-feature separability (sorted by worst-case family AUROC)

A feature with min_family_AUROC near 1 separates benign from *every* attack family on its own.

| feature                     |   AUROC_all |   min_family_AUROC | direction         |   attack_values_unseen_in_benign |   benign_median |   attack_median |
|:----------------------------|------------:|-------------------:|:------------------|---------------------------------:|----------------:|----------------:|
| DNS_QUERY_TYPE              |       0.560 |              0.603 | lower in attacks  |                            0.000 |           0.000 |           0.000 |
| SRC_TO_DST_IAT_STDDEV       |       0.589 |              0.603 | lower in attacks  |                            0.134 |         354.000 |          25.000 |
| DNS_TTL_ANSWER              |       0.559 |              0.602 | lower in attacks  |                            0.000 |           0.000 |           0.000 |
| PROTOCOL                    |       0.561 |              0.602 | lower in attacks  |                            0.000 |           6.000 |           6.000 |
| FLOW_DURATION_MILLISECONDS  |       0.613 |              0.585 | lower in attacks  |                            0.224 |        2259.500 |         367.000 |
| NUM_PKTS_128_TO_256_BYTES   |       0.542 |              0.585 | lower in attacks  |                            0.000 |           2.000 |           1.000 |
| DURATION_IN                 |       0.605 |              0.584 | lower in attacks  |                            0.220 |        2201.000 |         364.000 |
| SRC_TO_DST_IAT_MAX          |       0.625 |              0.583 | lower in attacks  |                            0.202 |        1161.000 |         103.000 |
| OUT_BYTES                   |       0.533 |              0.582 | higher in attacks |                            0.679 |        1569.000 |        1136.000 |
| TCP_WIN_MAX_IN              |       0.666 |              0.580 | higher in attacks |                            0.017 |        8192.000 |        8192.000 |
| DST_TO_SRC_IAT_STDDEV       |       0.566 |              0.576 | lower in attacks  |                            0.064 |         286.000 |          33.000 |
| SERVER_TCP_FLAGS            |       0.601 |              0.572 | higher in attacks |                            0.000 |          26.000 |          27.000 |
| SRC_TO_DST_IAT_MIN          |       0.511 |              0.570 | lower in attacks  |                            0.105 |           0.000 |           0.000 |
| DST_TO_SRC_IAT_MAX          |       0.608 |              0.566 | lower in attacks  |                            0.101 |         953.000 |         129.000 |
| NUM_PKTS_1024_TO_1514_BYTES |       0.593 |              0.565 | lower in attacks  |                            0.000 |           0.000 |           0.000 |

## S2 Shallow decision trees (benign vs attack, 5-fold CV AUROC)

- depth 1: AUROC = 0.7207
- depth 2: AUROC = 0.8363
- depth 3: AUROC = 0.8892

Depth-3 rules (class 1 = attack):
```
|--- DST_TO_SRC_SECOND_BYTES <= 5.500
|   |--- NUM_PKTS_128_TO_256_BYTES <= 0.500
|   |   |--- LONGEST_FLOW_PKT <= 974.000
|   |   |   |--- class: 0
|   |   |--- LONGEST_FLOW_PKT >  974.000
|   |   |   |--- class: 1
|   |--- NUM_PKTS_128_TO_256_BYTES >  0.500
|   |   |--- DST_TO_SRC_AVG_THROUGHPUT <= 8738.500
|   |   |   |--- class: 0
|   |   |--- DST_TO_SRC_AVG_THROUGHPUT >  8738.500
|   |   |   |--- class: 0
|--- DST_TO_SRC_SECOND_BYTES >  5.500
|   |--- TCP_WIN_MAX_OUT <= 23339.500
|   |   |--- L7_PROTO <= 134.000
|   |   |   |--- class: 0
|   |   |--- L7_PROTO >  134.000
|   |   |   |--- class: 1
|   |--- TCP_WIN_MAX_OUT >  23339.500
|   |   |--- NUM_PKTS_1024_TO_1514_BYTES <= 1.500
|   |   |   |--- class: 1
|   |   |--- NUM_PKTS_1024_TO_1514_BYTES >  1.500
|   |   |   |--- class: 0

```

## S3 Greedy feature removal (RF benign vs attack, 5-fold CV)

If AUROC stays near 1 after many removals, the separation is spread over many features (a capture-level difference), not one leaky column.

| removed_so_far                                                                                                                                                                            |   RF_AUROC | next_most_important       |
|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------:|:--------------------------|
| (none)                                                                                                                                                                                    |     0.9614 | TCP_WIN_MAX_OUT           |
| TCP_WIN_MAX_OUT                                                                                                                                                                           |     0.9615 | L7_PROTO                  |
| TCP_WIN_MAX_OUT, L7_PROTO                                                                                                                                                                 |     0.9609 | MAX_IP_PKT_LEN            |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN                                                                                                                                                 |     0.9608 | LONGEST_FLOW_PKT          |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN, LONGEST_FLOW_PKT                                                                                                                               |     0.9606 | DST_TO_SRC_SECOND_BYTES   |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN, LONGEST_FLOW_PKT, DST_TO_SRC_SECOND_BYTES                                                                                                      |     0.9602 | IN_BYTES                  |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN, LONGEST_FLOW_PKT, DST_TO_SRC_SECOND_BYTES, IN_BYTES                                                                                            |     0.9600 | NUM_PKTS_UP_TO_128_BYTES  |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN, LONGEST_FLOW_PKT, DST_TO_SRC_SECOND_BYTES, IN_BYTES, NUM_PKTS_UP_TO_128_BYTES                                                                  |     0.9599 | SRC_TO_DST_AVG_THROUGHPUT |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN, LONGEST_FLOW_PKT, DST_TO_SRC_SECOND_BYTES, IN_BYTES, NUM_PKTS_UP_TO_128_BYTES, SRC_TO_DST_AVG_THROUGHPUT                                       |     0.9602 | SERVER_TCP_FLAGS          |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN, LONGEST_FLOW_PKT, DST_TO_SRC_SECOND_BYTES, IN_BYTES, NUM_PKTS_UP_TO_128_BYTES, SRC_TO_DST_AVG_THROUGHPUT, SERVER_TCP_FLAGS                     |     0.9590 | SRC_TO_DST_IAT_AVG        |
| TCP_WIN_MAX_OUT, L7_PROTO, MAX_IP_PKT_LEN, LONGEST_FLOW_PKT, DST_TO_SRC_SECOND_BYTES, IN_BYTES, NUM_PKTS_UP_TO_128_BYTES, SRC_TO_DST_AVG_THROUGHPUT, SERVER_TCP_FLAGS, SRC_TO_DST_IAT_AVG |     0.9594 | TCP_FLAGS                 |

## S4 Held-out family vs unseen benign (RF trained on benign + other families)

Shortcut features removed in the second column: ['TCP_WIN_MAX_OUT', 'L7_PROTO', 'MAX_IP_PKT_LEN', 'LONGEST_FLOW_PKT', 'DST_TO_SRC_SECOND_BYTES', 'IN_BYTES', 'NUM_PKTS_UP_TO_128_BYTES', 'SRC_TO_DST_AVG_THROUGHPUT', 'SERVER_TCP_FLAGS', 'SRC_TO_DST_IAT_AVG']

| held_out     |   AUROC_all_features |   AUROC_without_10_shortcut |
|:-------------|---------------------:|----------------------------:|
| Bot          |               0.8645 |                      0.9180 |
| BruteForce   |               0.9720 |                      0.9518 |
| DoS          |               0.9565 |                      0.9322 |
| Infiltration |               0.5476 |                      0.5380 |
| WebAttack    |               0.9229 |                      0.8539 |

