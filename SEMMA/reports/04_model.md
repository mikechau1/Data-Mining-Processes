# Model — group-aware comparison and validation selection

**Status:** completed. The model plan and validation choice were frozen before opening assessment labels.

## Design

The target is binary `PitNextLap`. Three predeclared candidates were compared:

1. Constant-prior `DummyClassifier` baseline.
2. Logistic regression (`C=1`, `lbfgs`, maximum 500 iterations).
3. Histogram gradient boosting (120 iterations, learning rate 0.08, 15 leaf nodes, L2=5, early stopping disabled).

The training partition was evaluated using three-fold shuffled `StratifiedGroupKFold` with seed 42 and exact approved-feature groups held together. Every fold fitted its own numeric imputer/scaler and categorical imputer/one-hot encoder. No class weighting or resampling was used. The untouched validation partition selected the model by ROC-AUC, with average precision as tie-breaker. Accuracy, precision, recall and F1 at 0.5 are descriptive only; 0.5 was not optimized as an operational threshold.

## Cross-validation results

Means and sample standard deviations across three training folds:

| Model | ROC-AUC | Average precision | Log loss | Brier |
|---|---:|---:|---:|---:|
| Prior baseline | 0.5000 ± 0.0000 | 0.1990 ± 0.0000 | 0.4990 ± 0.0000 | 0.1594 ± 0.0000 |
| Logistic regression | 0.8327 ± 0.0004 | 0.5368 ± 0.0031 | 0.3821 ± 0.0010 | 0.1211 ± 0.0001 |
| Histogram gradient boosting | **0.9066 ± 0.0010** | **0.6990 ± 0.0042** | **0.2975 ± 0.0013** | **0.0921 ± 0.0004** |

## Validation results and selection

| Model | ROC-AUC | Average precision | Log loss | Brier | Accuracy at 0.5 |
|---|---:|---:|---:|---:|---:|
| Prior baseline | 0.5000 | 0.1990 | 0.4990 | 0.1594 | 0.8010 |
| Logistic regression | 0.8330 | 0.5385 | 0.3817 | 0.1210 | 0.8272 |
| Histogram gradient boosting | **0.9075** | **0.6992** | **0.2971** | **0.0922** | **0.8692** |

Histogram gradient boosting was selected. It exceeded the proposed validation target of ROC-AUC 0.55 (constant-prior 0.50 plus 0.05). The model was refit on all 351,312 train plus validation rows and saved as `models/semma_f1_pitnextlap.joblib`. SHA-256 and validation decision are recorded in `artifacts/model/model_lock.json`.

The very high 80.1% baseline accuracy comes from always predicting no pit; it has zero recall. This makes accuracy an especially weak headline metric. The model is used for ranking and probability assessment; no decision threshold or intervention is recommended.

## Reproducibility and limits

Seeds, candidate configurations, fold metrics, dependency versions and frozen input-contract hashes are saved in `artifacts/model/`. This is a modest, fixed comparison rather than exhaustive hyperparameter optimization. Similar cross-validation and validation scores support stability under this split design; they do not establish real-race or future-season generalization. Assessment was not opened until this model and its feature/sampling contracts were locked.
