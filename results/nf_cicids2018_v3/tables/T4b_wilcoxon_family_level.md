**nf_cicids2018_v3: paired Wilcoxon vs reference, one pair per held-out family (seed-averaged), Holm-corrected. With n families the smallest attainable two-sided p is 2/2^n.**

|                                  | reference   |   n_pairs |   ref_mean |   method_mean |   W |      p |   rank_biserial |   p_holm |
|:---------------------------------|:------------|----------:|-----------:|--------------:|----:|-------:|----------------:|---------:|
| ('AUROC', 'Autoencoder')         | ProtoNet    |         5 |     0.852  |        0.9166 |   0 | 0.0625 |         -1      |   0.5625 |
| ('AUROC', 'Energy')              | ProtoNet    |         5 |     0.852  |        0.7339 |   1 | 0.125  |          0.8667 |   0.75   |
| ('AUROC', 'IsolationForest')     | ProtoNet    |         5 |     0.852  |        0.7483 |   1 | 0.125  |          0.8667 |   0.75   |
| ('AUROC', 'MSP')                 | ProtoNet    |         5 |     0.852  |        0.63   |   0 | 0.0625 |          1      |   0.5625 |
| ('AUROC', 'MSP-RF')              | ProtoNet    |         5 |     0.852  |        0.8119 |   3 | 0.3125 |          0.6    |   0.75   |
| ('AUROC', 'Mahalanobis')         | ProtoNet    |         5 |     0.852  |        0.8986 |   3 | 0.3125 |         -0.6    |   0.75   |
| ('AUROC', 'OCSVM')               | ProtoNet    |         5 |     0.852  |        0.6913 |   0 | 0.0625 |          1      |   0.5625 |
| ('AUROC', 'Siamese')             | ProtoNet    |         5 |     0.852  |        0.7786 |   1 | 0.125  |          0.8667 |   0.75   |
| ('AUROC', 'kNN')                 | ProtoNet    |         5 |     0.852  |        0.8976 |   2 | 0.1875 |         -0.7333 |   0.75   |
| ('FPR@95TPR', 'Autoencoder')     | ProtoNet    |         5 |     0.3406 |        0.1971 |   2 | 0.1875 |         -0.7333 |   0.75   |
| ('FPR@95TPR', 'Energy')          | ProtoNet    |         5 |     0.3406 |        0.5057 |   0 | 0.0625 |          1      |   0.5625 |
| ('FPR@95TPR', 'IsolationForest') | ProtoNet    |         5 |     0.3406 |        0.5546 |   0 | 0.0625 |          1      |   0.5625 |
| ('FPR@95TPR', 'MSP')             | ProtoNet    |         5 |     0.3406 |        0.579  |   0 | 0.0625 |          1      |   0.5625 |
| ('FPR@95TPR', 'MSP-RF')          | ProtoNet    |         5 |     0.3406 |        0.397  |   6 | 0.8125 |          0.2    |   1      |
| ('FPR@95TPR', 'Mahalanobis')     | ProtoNet    |         5 |     0.3406 |        0.2259 |   3 | 0.3125 |         -0.6    |   0.9375 |
| ('FPR@95TPR', 'OCSVM')           | ProtoNet    |         5 |     0.3406 |        0.6554 |   0 | 0.0625 |          1      |   0.5625 |
| ('FPR@95TPR', 'Siamese')         | ProtoNet    |         5 |     0.3406 |        0.4921 |   0 | 0.0625 |          1      |   0.5625 |
| ('FPR@95TPR', 'kNN')             | ProtoNet    |         5 |     0.3406 |        0.3178 |   7 | 1      |         -0.0667 |   1      |
| ('TPR@1%FPR', 'Autoencoder')     | ProtoNet    |         5 |     0.1533 |        0.2851 |   3 | 0.3125 |         -0.6    |   1      |
| ('TPR@1%FPR', 'Energy')          | ProtoNet    |         5 |     0.1533 |        0.0864 |   3 | 0.3125 |          0.6    |   1      |
| ('TPR@1%FPR', 'IsolationForest') | ProtoNet    |         5 |     0.1533 |        0.0311 |   0 | 0.0625 |          1      |   0.5625 |
| ('TPR@1%FPR', 'MSP')             | ProtoNet    |         5 |     0.1533 |        0.0308 |   1 | 0.125  |          0.8667 |   0.875  |
| ('TPR@1%FPR', 'MSP-RF')          | ProtoNet    |         5 |     0.1533 |        0.2252 |   2 | 0.1875 |         -0.7333 |   1      |
| ('TPR@1%FPR', 'Mahalanobis')     | ProtoNet    |         5 |     0.1533 |        0.3936 |   2 | 0.1875 |         -0.7333 |   1      |
| ('TPR@1%FPR', 'OCSVM')           | ProtoNet    |         5 |     0.1533 |        0.0759 |   3 | 0.3125 |          0.6    |   1      |
| ('TPR@1%FPR', 'Siamese')         | ProtoNet    |         5 |     0.1533 |        0.1129 |   4 | 0.4375 |          0.4667 |   1      |
| ('TPR@1%FPR', 'kNN')             | ProtoNet    |         5 |     0.1533 |        0.3414 |   0 | 0.0625 |         -1      |   0.5625 |
