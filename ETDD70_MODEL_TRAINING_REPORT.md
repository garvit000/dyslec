# ETDD70 Model Training Report (Prompt 7A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Track:** Track A (Complementary Behavioural Eye-Tracking; `ds003126` neuroimaging remains the primary research contribution)  
**Execution Date:** 2026-12-18  
**Run ID:** `etdd70_prompt7a_main` (`configs/training/etdd70_prompt7a.yaml`)  
**Code Base Commit:** `d6ffc2d` (pre-Prompt 7A baseline)

---

## 1. Execution Summary & Cohort Verification

- **Cohort Verified:** **`70`** unique participants (`35` `dyslexic`, `mapped_label=1`; `35` `non-dyslexic`, `mapped_label=0`), aligned identically across all five feature tables and `data/processed/etdd70/features/etdd70_labels.parquet`.
- **QC & Pupil Features Excluded:** All `12` QC/pupil features (`*_qc_zero_gaze_both_pct`, `*_qc_valid_pupil_pct`, `*_pupil_left_valid_mean`, `*_pupil_right_valid_mean`) remained isolated in `etdd70_qc_pupil_separate.parquet` and were excluded from all training matrices.
- **Configurations Executed:** **`30 / 30`** fixed-family configurations (`5` feature sets × `6` models) + **`1`** prespecified `E4` nested model-selection procedure (**`0` failures**).
- **Fitted Artifacts:** `150` outer-fold pipelines saved under `outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/pipelines/`, `3,025` inner-CV candidate evaluations recorded, and `2,100` out-of-fold participant predictions generated (`30 × 70`).
- **Execution Environment & Runtime:** Local Windows 11 CPU execution (`n_jobs_search=2`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`), total runtime **`415.147 s` (~6.92 min)**, experiment output storage **`10.536 MB`**, remaining free disk space **`13.35 GB`**.

---

## 2. Exact Dependency Versions

| Dependency | Version |
| :--- | :--- |
| Python | `3.10.6` (`Windows-10-10.0.26200-SP0`) |
| `numpy` | `2.1.3` |
| `pandas` | `2.2.3` |
| `scipy` | `1.15.3` |
| `scikit-learn` | `1.7.2` |
| `xgboost` | `3.2.0` |
| `lightgbm` | `4.6.0` |
| `matplotlib` | `3.10.8` |
| `joblib` | `1.5.3` |
| `pyarrow` | `25.0.1` |

---

## 3. Feature Sets & Prespecified Hierarchy

| Key | Feature Set | Role | Input Features | Mean Retained Features (Range) |
| :--- | :--- | :--- | :---: | :---: |
| **`E4_combined_3task`** | `combined_3task` | **Prespecified Primary** | `99` | `86.2–96.0` (`79–96`) |
| `E1_T1_Syllables` | `T1_Syllables` | Secondary Comparative | `33` | `28.0–32.0` (`27–32`) |
| `E2_T4_Meaningful_Text` | `T4_Meaningful_Text` | Secondary Comparative | `33` | `28.0–32.0` (`27–32`) |
| `E3_T5_Pseudo_Text` | `T5_Pseudo_Text` | Secondary Comparative | `33` | `28.0–32.0` (`25–32`) |
| `E5_combined_with_contrasts` | `combined_with_contrasts` | Secondary Comparative | `103` | `90.2–100.0` (`83–100`) |

---

## 4. Pipeline Architecture & Conservative Search Spaces

Every pipeline (`src/dyslec/experiments/models.py`) fits all learned steps strictly inside each training fold:
1. `SimpleImputer(strategy="median")`
2. `VarianceThreshold(threshold=0.0)` (removes constant features such as `*_n_between_line_regress_trial` in-fold only)
3. `CorrelationThresholdFilter(threshold in {None, 0.98})` (in-fold collinearity pruning)
4. `StandardScaler()` (**only** for `logistic_regression` and `svm`; omitted for `dummy`, `random_forest`, `xgboost`, `lightgbm`)

Primary inner-CV optimisation metric: **`balanced_accuracy`** (seed `42`, `3` inner stratified participant-grouped folds, bounded budget of `24` candidates per non-dummy model). Classification uses prespecified default `0.5` probability decision rules (`predict`), with continuous scores defined as `predict_proba[:, 1]` (or 5-fold internal Platt-scaled `predict_proba[:, 1]` fitted inside the outer training fold for `SVC`).

---

## 5. Primary Results (`E4_combined_3task`, 99 Features)

### 5.1 Primary Nested Model-Selection Procedure (Section 8)
Selecting both model family and hyperparameters strictly via inner 3-fold CV within each outer training fold yielded:
- **Selected Families Across Folds:** Fold 0: `logistic_regression` (`C=0.05, l2, corr=None`), Fold 1: `logistic_regression` (`C=0.1, l2, corr=0.98`), Fold 2: `logistic_regression` (`C=0.05, l2, corr=0.98`), Fold 3: `logistic_regression` (`C=0.5, l1, corr=None`), Fold 4: `random_forest` (`n_estimators=50, max_depth=5, min_samples_leaf=6, max_features=0.3, corr=None`).
- **Outer-Fold Mean ± SD:** Balanced Accuracy **`0.8345 ± 0.1517`**, Accuracy `0.8286`, F1 `0.8135`, ROC-AUC `0.9050`, PR-AUC (Average Precision) `0.9342`, Sensitivity `0.7643`, Specificity `0.9048`, MCC `0.6760`.
- **Pooled OOF (`N=70`):** Balanced Accuracy `0.8286`, ROC-AUC `0.8759`, PR-AUC `0.9083`, F1 `0.8125`, Confusion Matrix: `TN=32, FP=3, FN=9, TP=26`.

### 5.2 Fixed-Family `E4` Outer-CV Results

| Model | Outer Bal. Acc (Mean ± SD) | Outer Acc | Outer F1 | Outer ROC-AUC | Outer PR-AUC | Sensitivity | Specificity | MCC | Pooled OOF Bal. Acc / ROC-AUC | Pooled CM (TN/FP/FN/TP) | Runtime (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `logistic_regression` | **`0.8762 ± 0.0877`** | `0.8714` | `0.8673` | `0.9384` | `0.9584` | `0.8143` | `0.9381` | `0.7594` | `0.8714 / 0.9184` | `33 / 2 / 7 / 28` | `6.56` |
| `svm` | `0.8234 ± 0.1148` | `0.8143` | `0.8034` | `0.9213` | `0.9480` | `0.7643` | `0.8825` | `0.6451` | `0.8143 / 0.8865` | `31 / 4 / 9 / 26` | `7.36` |
| `xgboost` | `0.7948 ± 0.1249` | `0.7857` | `0.7768` | `0.8884` | `0.8992` | `0.7929` | `0.7968` | `0.5904` | `0.7857 / 0.8555` | `28 / 7 / 8 / 27` | `11.99` |
| `lightgbm` | `0.7694 ± 0.1107` | `0.7571` | `0.7545` | `0.8702` | `0.8858` | `0.7643` | `0.7746` | `0.5340` | `0.7571 / 0.8314` | `27 / 8 / 9 / 26` | `9.08` |
| `random_forest` | `0.7538 ± 0.1356` | `0.7429` | `0.7352` | `0.8970` | `0.9121` | `0.7393` | `0.7683` | `0.5065` | `0.7429 / 0.8539` | `27 / 8 / 10 / 25` | `40.52` |
| `dummy` (stratified) | `0.5206 ± 0.0393` | `0.5286` | `0.5073` | `0.5206` | `0.5115` | `0.5014` | `0.5397` | `0.0414` | `0.5286 / 0.5286` | `19 / 16 / 17 / 18` | `0.52` |

---

## 6. Generated Output Artifacts (`outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/`)

- `experiment_results.csv`, `fold_metrics.csv`, `hyperparameter_search_results.csv`, `oof_predictions.csv`
- `model_comparison_e4.csv`, `task_comparison.csv`, `nested_model_selection_results.csv`, `nested_model_selection_oof.csv`
- `overfitting_assessment.csv`, `runtime_summary.csv`, `split_manifest.json`, `manifest.json`, `reproducibility_manifest.json`
- Plots (`plots/`): `confusion_matrices_e4.png`, `roc_curves_e4.png`, `pr_curves_e4.png`, `task_comparison.png`, `overfitting_gaps_e4.png`

---

## 7. Scientific Caveats & Next Stage Scope

- **No External Validation or Clinical Readiness:** Results reflect 5-fold nested cross-validation on `70` Czech children (`N=14` per outer test fold). They do not establish external generalisation or clinical diagnostic readiness.
- **Modality Independence:** Eye-tracking classification results here are strictly Track A behavioural benchmarks and do not demonstrate neuroimaging-based diagnosis (`ds003126`).
- **Deferred to Prompt 8A:** Final SHAP explainability, participant-level label permutation testing, and final research claims were intentionally not run in Prompt 7A.
