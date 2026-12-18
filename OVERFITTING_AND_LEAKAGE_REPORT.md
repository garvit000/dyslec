# Overfitting and Leakage Audit Report (Prompt 7A)

**Dataset:** ETDD70 (`70` participants; `33` to `103` features -> feature-to-participant ratio up to `1.471`)  
**Source Table:** `outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/overfitting_assessment.csv`

---

## 1. Leakage Prevention Verification

- **Strict Outer-Test Isolation:** Outer test data (`14` participants/fold) were never accessed for missing-value imputation, `VarianceThreshold`, `CorrelationThresholdFilter`, `StandardScaler`, hyperparameter search, or model selection.
- **No Global Filtering:** The `3` constant features (`*_n_between_line_regress_trial`) and `26` high-collinearity pairs (`|r| >= 0.98`) identified in Prompt 6A were **not** removed globally prior to CV; all filtering was executed inside training folds.
- **No Forbidden Columns or QC/Pupil Confounds:** Verified `0` forbidden columns and `0` QC/pupil columns in all `5` feature sets.
- **No Synthetic Oversampling or PCA:** `SMOTE` and `PCA` were disabled (`etdd70_prompt7a.yaml`), as the cohort is balanced (`35 / 35`).

---

## 2. Overfitting Gap Assessment on Primary `E4_combined_3task` (`99` Features)

| Model | Features Retained Mean (Min–Max) | Unique Fold Configs (`/5`) | Outer Train Bal. Acc | Inner CV Bal. Acc | Outer Test Bal. Acc | Train − Outer Gap | Inner − Outer Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `logistic_regression` | `89.6 (80–96)` | `5` | `0.9250` | `0.8775` | `0.8762` | **`+0.0488`** | **`+0.0013`** |
| `svm` | `92.6 (79–96)` | `2` | `0.9394` | `0.8583` | `0.8234` | `+0.1160` | `+0.0349` |
| `random_forest` | `86.2 (79–96)` | `5` | `0.9504` | `0.8717` | `0.7538` | **`+0.1967`** | **`+0.1179`** |
| `xgboost` | `89.4 (79–96)` | `4` | `0.9571` | `0.8417` | `0.7948` | `+0.1623` | `+0.0469` |
| `lightgbm` | `89.6 (80–96)` | `4` | `0.9571` | `0.8413` | `0.7694` | `+0.1877` | `+0.0719` |
| **`E4` Nested Model Selection** | `89.6 (80–96)` | `5` | `0.9359` | `0.8882` | `0.8345` | `+0.1013` | `+0.0537` |

### Key Findings
1. **Substantial Overfitting in High-Dimensional Tree Ensembles:** Even with conservative depths (`2–5`) and minimum leaf constraints, `random_forest` (`+0.1967`), `lightgbm` (`+0.1877`), and `xgboost` (`+0.1623`) exhibited large train-to-outer gaps on `E4` (`99` features, `56` training participants), compared with `logistic_regression` (`+0.0488` train-outer gap, `+0.0013` inner-outer gap) and `E5 logistic_regression` (`+0.0214` train-outer gap).
2. **Hyperparameter Variability Across Folds:** With `37–38` inner training samples per inner split, optimal hyperparameters varied across outer folds (`4–5` unique configs out of `5` folds for most models; `svm` was most stable with `2` unique configs on `E4`, selecting linear `C=0.01` in Folds 0–3).
3. **Selection Optimism ("Winner's Curse"):** In `E4` nested model selection, picking the highest inner-CV family per fold raised the mean inner score (`0.8882`), yet produced an outer-test score of `0.8345` (`inner - outer = +0.0537`), reinforcing why outer test evaluation is essential and why small-sample `N=70` scores must be interpreted cautiously.
4. **In-Fold Dimensionality Reduction:** `VarianceThreshold` consistently removed the `3` constant `*_n_between_line_regress_trial` features (`99 -> 96`, `33 -> 32`, `103 -> 100`), and when `corr__threshold=0.98` was selected, in-fold correlation pruning further reduced retained features to `79–80` on `E4` (`83–84` on `E5`, `25–27` on single tasks).
