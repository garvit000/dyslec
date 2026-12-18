# ETDD70 Robustness and Sensitivity Report (Experiment D — Prompt 8B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-18 | **Random Seed:** `42` | **Feature Set:** `E4_combined_3task` (`99` features)

---

## 1. Research Question
How sensitive are `ETDD70` classification performance, calibration, and sample-size scaling to reasonable analytical choices (correlation pruning, variance filtering, imputation, feature scaling, hyperparameters, training sample size, and probability calibration)?

## 2. Dataset and Participant Details
- **Cohort:** `70` unique `ETDD70` participants (`35` dyslexic, `35` non-dyslexic), `99` `E4` features (`0` NaNs in actual data).

## 3. Experimental Methodology
One-factor-at-a-time (OFAT) perturbations were executed serially (`n_jobs=1`) around a standard `E4` baseline (`SimpleImputer(median) -> VarianceThreshold(0.0) -> CorrelationThresholdFilter(0.98) -> StandardScaler -> inner-CV tuned LR/SVM`):
1. Correlation threshold: `None`, `0.99`, `0.98`, `0.95`, `0.90`.
2. Fold-local `VarianceThreshold(0.0)`: `enabled` vs `disabled`.
3. Scaling choices: `standard`, `robust`, `minmax`, `none`.
4. Imputation: `median`, `mean`, `knn` (`n_neighbors=5`) on actual `E4` (`0` NaNs) plus a controlled `5%` MCAR missingness stress test.
5. Hyperparameter sensitivity across Prompt 7A's `3,025` logged inner-CV evaluations (`e4_hyperparameter_sensitivity.csv`).
6. Participant-level learning curves (`N_train in {16, 24, 32, 40, 48, 56}`) evaluated on untouched outer test folds.
7. Probability calibration (Brier score, 5-bin ECE) on Prompt 7A uncalibrated `E4` OOF predictions plus in-fold `CalibratedClassifierCV` (`sigmoid`, `isotonic`).

## 4. Exact Feature Sets
All `99` predictive features of `E4_combined_3task` (with `VarianceThreshold` removing the `3` constant `*_n_between_line_regress_trial` features inside folds when enabled).

## 5. Cross-Validation Design
Identical `5 × 3` `StratifiedGroupKFold` splits (`split_manifest.json`). All preprocessing, scaling, imputation, and calibration steps were fitted strictly inside training folds.

## 6. Results
Sources: `outputs/experiments/etdd70_prompt8b/exp_d_{preprocessing_sensitivity,learning_curves,calibration_summary}.csv` and `e4_hyperparameter_sensitivity.csv` (see figures `learning_curves_e4.png` and `calibration_curves_e4.png`).

### 6.1 OFAT Preprocessing Sensitivity (`E4`, `LogisticRegression` & `SVM`)

| Factor | Value | LR Bal. Acc (Mean ± SD) | LR ROC-AUC | SVM Bal. Acc (Mean ± SD) | SVM ROC-AUC |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `correlation_threshold` | `none` | `0.8929 ± 0.0904` | `0.9671` | `0.8276 ± 0.1078` | `0.9047` |
| `correlation_threshold` | `0.99` | `0.8643 ± 0.0985` | `0.9344` | `0.8401 ± 0.1151` | `0.9213` |
| `correlation_threshold` | `0.98` *(OFAT ref.)* | `0.8476 ± 0.0897` | `0.9261` | `0.8401 ± 0.1151` | `0.9213` |
| `correlation_threshold` | `0.95` | `0.8817 ± 0.0762` | `0.9671` | `0.8202 ± 0.1411` | `0.8968` |
| `correlation_threshold` | `0.90` | `0.8550 ± 0.0875` | `0.9257` | `0.8268 ± 0.0993` | `0.9093` |
| `variance_filter` | `enabled` / `disabled` | `0.8476 / 0.8476` | `0.9261 / 0.9261` | `0.8401 / 0.8401` | `0.9213 / 0.9213` |
| `scaler` | `standard` | `0.8476 ± 0.0897` | `0.9261` | `0.8401 ± 0.1151` | `0.9213` |
| `scaler` | `minmax` | `0.8494 ± 0.1195` | `0.9298` | `0.8679 ± 0.1277` | `0.9254` |
| `scaler` | `robust` | `0.8089 ± 0.1391` | `0.8685` | `0.7982 ± 0.1299` | `0.8520` |
| `scaler` | `none` | `0.7540 ± 0.1563` | `0.8766` | `0.8244 ± 0.1357` | `0.9299` |
| `imputer_actual_e4` | `median` / `mean` / `knn` | `0.8476` (identical) | `0.9261` | — | — |
| `imputer_5pct_mcar_stress` | `median` / `mean` / `knn` | `0.8804 / 0.8804 / 0.8929` | `0.9462 / 0.9462 / 0.9590` | — | — |

### 6.2 Participant-Level Learning Curves (`E4`)
- **`logistic_regression` (`C=0.1, l2`):** `N_train=16`: Train `0.9889` / Test `0.8387 ± 0.1245` (AUC `0.9088`) → `N_train=32`: Train `0.9808` / Test `0.8387 ± 0.1191` (`0.9216`) → `N_train=56`: Train `0.9356` / Test `0.8226 ± 0.1156` (`0.8969`).
- **`random_forest` (`depth=3, leaf=4`):** `N_train=16`: Train `0.9750` / Test `0.8050 ± 0.0482` (AUC `0.9254`) → `N_train=32`: Train `0.9620` / Test `0.8351 ± 0.1117` (`0.9133`) → `N_train=56`: Train `0.9393` / Test `0.8208 ± 0.1127` (`0.9217`).

### 6.3 Probability Calibration & Brier Score (`E4` OOF, `N=70`)

| Source / Model | Calibration | Brier Score | 5-Bin ECE | Pooled ROC-AUC | Pooled Bal. Acc |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `logistic_regression` (Prompt 7A) | `none` | **`0.1184`** | `0.1146` | `0.9184` | `0.8714` |
| `svm` (Prompt 7A) | `none` *(Platt)* | `0.1284` | `0.0451` | `0.8865` | `0.8143` |
| `nested_model_selection` (Prompt 7A) | `none` | `0.1407` | `0.0852` | `0.8759` | `0.8286` |
| `xgboost` (Prompt 7A) | `none` | `0.1502` | **`0.0413`** | `0.8555` | `0.7857` |
| `random_forest` (Prompt 7A) | `none` | `0.1545` | `0.1016` | `0.8539` | `0.7429` |
| `lightgbm` (Prompt 7A) | `none` | `0.1654` | `0.0519` | `0.8314` | `0.7571` |
| `logistic_regression` (Prompt 8B) | `sigmoid` (in-fold) | `0.1340` | `0.0867` | `0.8865` | `0.8429` |
| `logistic_regression` (Prompt 8B) | `isotonic` (in-fold) | `0.1358` | `0.0895` | `0.8682` | `0.8286` |

## 7. Statistical Limitations
At `N=56` outer training participants, fold-level fluctuations (`±0.08`–`0.16` SD) are comparable in magnitude to small OFAT preprocessing deltas (`±0.01`–`0.04`). None of the OFAT variants should be selectively promoted based on outer test scores.

## 8. Interpretation
1. **Scaling is essential for linear models:** Omitting scaling caused a `~9.4` percentage-point drop in `LogisticRegression` balanced accuracy (`0.8476 → 0.7540`), and `RobustScaler` degraded both `LR` (`0.8089`) and `SVM` (`0.7982`). `StandardScaler` and `MinMaxScaler` performed stably.
2. **Moderate correlation-threshold sensitivity:** `LogisticRegression` varied between `0.8476` (`0.98`) and `0.8929` (`none`), while `SVM` varied modestly (`0.8202–0.8401`). Because `E4` has `0` NaNs, `median`, `mean`, and `knn` imputers are bit-identical on actual data and remain robust (`0.8804–0.8929`) under 5% MCAR masking.
3. **In-fold post-hoc calibration hurts small-N discrimination:** Fitting `CalibratedClassifierCV` inside `N=56` folds reduced effective training size per base estimator (`~37` samples), worsening `LogisticRegression` Brier score (`0.1184 → 0.1340/0.1358`) and ROC-AUC (`0.9184 → 0.8865/0.8682`), though `ECE` improved slightly (`0.1146 → 0.0867`).
4. **Learning-curve plateau:** Mean outer test accuracy does not rise monotonically from `32` to `56` training participants (`~0.82–0.84`), confirming that sample size (`N=70` total) limits precision.

## 9. Reproducibility Information
- **Code:** `src/dyslec/experiments/prompt8b/experiment_d.py` (`run_experiment_d_robustness`)
- **Outputs:** `outputs/experiments/etdd70_prompt8b/exp_d_*.csv`, `e4_hyperparameter_sensitivity.csv`, `plots/{learning_curves_e4,calibration_curves_e4}.png`
