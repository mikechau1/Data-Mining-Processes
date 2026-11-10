# Assess — one-time held-out evaluation

**Status:** completed once on the reserved 87,828-row labeled assessment partition after selection and final refit were locked. No model or threshold was changed after scoring.

## Main results

The assessment set contains 17,476 positive rows, **19.898%** prevalence. Results for the frozen histogram gradient boosting pipeline:

| Metric | Frozen model | Constant-prior baseline |
|---|---:|---:|
| ROC-AUC | **0.9077** | 0.5000 |
| Average precision | **0.6960** | 0.1990 (prevalence) |
| Log loss | **0.2971** | 0.4990 |
| Brier score | **0.0923** | 0.1594 |
| Accuracy at 0.5 | **0.8690** | 0.8010 |
| Precision at 0.5 | **0.6969** | 0.0000 |
| Recall at 0.5 | **0.6044** | 0.0000 |
| F1 at 0.5 | **0.6473** | 0.0000 |

At the unoptimized 0.5 display cutoff, the confusion matrix has 65,758 true negatives, 4,594 false positives, 6,914 false negatives and 10,562 true positives. These counts are not a recommended operational decision policy; the cost of missing a pit event versus raising an alert has not been specified.

Relative to the constant-prior baseline, ROC-AUC rises by 0.4077, average precision by 0.4970, log loss improves by 0.2019 and Brier score improves by 0.0671. The proposed discrimination target of AUC ≥0.55 is met on the held-out synthetic distribution.

## Uncertainty and calibration

Five hundred paired bootstrap replicates resampled exact approved-feature groups. The resulting 95% percentile intervals are:

| Metric | 95% interval |
|---|---:|
| ROC-AUC | 0.9054–0.9100 |
| Average precision | 0.6886–0.7036 |
| Log loss | 0.2936–0.3003 |
| Brier score | 0.0910–0.0934 |

These intervals account for repeated identical feature vectors as resampling clusters, but not unknown dependence built into the synthetic generator. The ten-bin mean absolute calibration gap is 0.0193. In the highest-probability decile, mean prediction is 0.7068 while the observed rate is 0.7623, indicating underprediction in that bin. A production decision system would require calibration and threshold work on a separately governed development sample.

## Compound slices

| Compound | Rows | Pit prevalence | ROC-AUC | Brier |
|---|---:|---:|---:|---:|
| HARD | 33,885 | 0.3304 | 0.8749 | 0.1355 |
| INTERMEDIATE | 3,545 | 0.1501 | 0.8879 | 0.0888 |
| MEDIUM | 42,428 | 0.1013 | 0.9083 | 0.0563 |
| SOFT | 7,702 | 0.1881 | 0.8729 | 0.1047 |
| WET | 268 | 0.0112 | 0.7447 | 0.0154 |

The wet slice is small and has very few positive examples; its AUC estimate is especially uncertain. Slices are descriptive and were not used for model selection.

## Interpretation

The model ranks synthetic rows substantially better than a constant-prior baseline and provides useful held-out probability ranking in this competition snapshot. It does **not** prove that real F1 pit stops can be forecast from live telemetry. Synthetic identity fields are not verified event keys, temporal generalization was not evaluated, timing for some excluded variables remains unknown, and the data-generating process may induce dependence not captured by exact duplicate grouping. There is no causal claim and no optimal strategy recommendation.

The complete metrics, predictions, figure and assessment lock are saved under `artifacts/assessment/`. The lock records the exact model/data hashes and the one-time scoring status.
