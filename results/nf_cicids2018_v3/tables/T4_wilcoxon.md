**nf_cicids2018_v3: paired Wilcoxon signed-rank vs reference over (family, seed) pairs, Holm-corrected**

|                                  | reference   |   n_pairs |   ref_mean |   method_mean |   W |      p |   rank_biserial |   p_holm |
|:---------------------------------|:------------|----------:|-----------:|--------------:|----:|-------:|----------------:|---------:|
| ('AUROC', 'Autoencoder')         | ProtoNet    |        25 |     0.852  |        0.9166 |  39 | 0.0004 |         -0.76   |   0.0021 |
| ('AUROC', 'Energy')              | ProtoNet    |        25 |     0.852  |        0.7339 |  34 | 0.0002 |          0.7908 |   0.0013 |
| ('AUROC', 'IsolationForest')     | ProtoNet    |        25 |     0.852  |        0.7483 |  32 | 0.0002 |          0.8031 |   0.0011 |
| ('AUROC', 'MSP')                 | ProtoNet    |        25 |     0.852  |        0.63   |   9 | 0      |          0.9446 |   0      |
| ('AUROC', 'MSP-RF')              | ProtoNet    |        25 |     0.852  |        0.8119 |  92 | 0.0588 |          0.4338 |   0.0683 |
| ('AUROC', 'Mahalanobis')         | ProtoNet    |        25 |     0.852  |        0.8986 |  68 | 0.0096 |         -0.5815 |   0.0289 |
| ('AUROC', 'OCSVM')               | ProtoNet    |        25 |     0.852  |        0.6913 |   0 | 0      |          1      |   0      |
| ('AUROC', 'Siamese')             | ProtoNet    |        25 |     0.852  |        0.7786 |  84 | 0.0342 |          0.4831 |   0.0683 |
| ('AUROC', 'kNN')                 | ProtoNet    |        25 |     0.852  |        0.8976 |  55 | 0.0028 |         -0.6615 |   0.0111 |
| ('FPR@95TPR', 'Autoencoder')     | ProtoNet    |        25 |     0.3406 |        0.1971 |  87 | 0.0422 |         -0.4646 |   0.1265 |
| ('FPR@95TPR', 'Energy')          | ProtoNet    |        25 |     0.3406 |        0.5057 |  36 | 0.0003 |          0.7785 |   0.0017 |
| ('FPR@95TPR', 'IsolationForest') | ProtoNet    |        25 |     0.3406 |        0.5546 |  26 | 0.0001 |          0.84   |   0.0005 |
| ('FPR@95TPR', 'MSP')             | ProtoNet    |        25 |     0.3406 |        0.579  |  31 | 0.0001 |          0.8092 |   0.001  |
| ('FPR@95TPR', 'MSP-RF')          | ProtoNet    |        25 |     0.3406 |        0.397  | 127 | 0.3525 |          0.2185 |   0.705  |
| ('FPR@95TPR', 'Mahalanobis')     | ProtoNet    |        25 |     0.3406 |        0.2259 |  78 | 0.0219 |         -0.52   |   0.0937 |
| ('FPR@95TPR', 'OCSVM')           | ProtoNet    |        25 |     0.3406 |        0.6554 |  16 | 0      |          0.9015 |   0.0001 |
| ('FPR@95TPR', 'Siamese')         | ProtoNet    |        25 |     0.3406 |        0.4921 |  76 | 0.0187 |          0.5323 |   0.0937 |
| ('FPR@95TPR', 'kNN')             | ProtoNet    |        25 |     0.3406 |        0.3178 | 160 | 0.9578 |         -0.0154 |   0.9578 |
| ('TPR@1%FPR', 'Autoencoder')     | ProtoNet    |        25 |     0.1533 |        0.2851 |  72 | 0.0258 |         -0.52   |   0.1292 |
| ('TPR@1%FPR', 'Energy')          | ProtoNet    |        25 |     0.1533 |        0.0864 |  79 | 0.0727 |          0.4275 |   0.2909 |
| ('TPR@1%FPR', 'IsolationForest') | ProtoNet    |        25 |     0.1533 |        0.0311 |  24 | 0.0005 |          0.8261 |   0.0047 |
| ('TPR@1%FPR', 'MSP')             | ProtoNet    |        25 |     0.1533 |        0.0308 |  53 | 0.0097 |          0.6159 |   0.0584 |
| ('TPR@1%FPR', 'MSP-RF')          | ProtoNet    |        25 |     0.1533 |        0.2252 | 135 | 0.4742 |         -0.1692 |   1      |
| ('TPR@1%FPR', 'Mahalanobis')     | ProtoNet    |        25 |     0.1533 |        0.3936 |  48 | 0.0021 |         -0.7046 |   0.0144 |
| ('TPR@1%FPR', 'OCSVM')           | ProtoNet    |        25 |     0.1533 |        0.0759 | 116 | 0.5034 |          0.1594 |   1      |
| ('TPR@1%FPR', 'Siamese')         | ProtoNet    |        25 |     0.1533 |        0.1129 | 137 | 0.7103 |          0.0867 |   1      |
| ('TPR@1%FPR', 'kNN')             | ProtoNet    |        25 |     0.1533 |        0.3414 |  39 | 0.0015 |         -0.74   |   0.0121 |
| ('macroF1@K=1', 'LogReg-raw')    | ProtoNet    |        25 |     0.6284 |        0.4726 |   0 | 0      |          1      |   0      |
| ('macroF1@K=1', 'ProtoNet-raw')  | ProtoNet    |        25 |     0.6284 |        0.4708 |   0 | 0      |          1      |   0      |
| ('macroF1@K=1', 'Siamese-kNN')   | ProtoNet    |        25 |     0.6284 |        0.6431 | 100 | 0.0957 |         -0.3846 |   0.1915 |
| ('macroF1@K=1', 'SimpleShot')    | ProtoNet    |        25 |     0.6284 |        0.635  | 142 | 0.5965 |         -0.1262 |   0.5965 |
| ('macroF1@K=1', 'kNN-raw')       | ProtoNet    |        25 |     0.6284 |        0.4708 |   0 | 0      |          1      |   0      |
| ('macroF1@K=5', 'LogReg-raw')    | ProtoNet    |        25 |     0.7083 |        0.6796 |  84 | 0.0342 |          0.4831 |   0.0683 |
| ('macroF1@K=5', 'ProtoNet-raw')  | ProtoNet    |        25 |     0.7083 |        0.5616 |   0 | 0      |          1      |   0      |
| ('macroF1@K=5', 'Siamese-kNN')   | ProtoNet    |        25 |     0.7083 |        0.7633 |   7 | 0      |         -0.9569 |   0      |
| ('macroF1@K=5', 'SimpleShot')    | ProtoNet    |        25 |     0.7083 |        0.7656 |  10 | 0      |         -0.9385 |   0      |
| ('macroF1@K=5', 'kNN-raw')       | ProtoNet    |        25 |     0.7083 |        0.6825 |  91 | 0.0551 |          0.44   |   0.0683 |
| ('macroF1@K=10', 'LogReg-raw')   | ProtoNet    |        25 |     0.7082 |        0.7418 |  85 | 0.0367 |         -0.4769 |   0.0734 |
| ('macroF1@K=10', 'ProtoNet-raw') | ProtoNet    |        25 |     0.7082 |        0.5868 |   1 | 0      |          0.9938 |   0      |
| ('macroF1@K=10', 'Siamese-kNN')  | ProtoNet    |        25 |     0.7082 |        0.7929 |   0 | 0      |         -1      |   0      |
| ('macroF1@K=10', 'SimpleShot')   | ProtoNet    |        25 |     0.7082 |        0.7877 |   3 | 0      |         -0.9815 |   0      |
| ('macroF1@K=10', 'kNN-raw')      | ProtoNet    |        25 |     0.7082 |        0.7439 |  85 | 0.0367 |         -0.4769 |   0.0734 |
