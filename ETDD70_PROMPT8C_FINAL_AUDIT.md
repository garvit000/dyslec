# ETDD70 Prompt 8C Scientific & Artifact Audit

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Audit Date:** 2026-12-19 | **Pre-Audit Base Commit:** `c9f357b` | **Status:** **PASSED (Zero Genuine Scientific Defects)**

---

## 1. ROC-AUC Discrepancy Investigation (`0.9384` vs. `0.9184`)

Audited directly against `outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/fold_metrics.csv`, `oof_predictions.csv`, `experiment_results.csv`, and `outputs/experiments/etdd70_prompt8b/stat_bootstrap_cis.csv`:

- **Prediction Source:** Identical `N=70` OOF predictions (`70` unique `subject_id`s, `y_score = predict_proba[:, 1]` for positive class `dyslexic=1`) from `E4_combined_3task` fixed-family `LogisticRegression`.
- **Per-Fold Outer ROC-AUCs (`14` test participants per fold):**
  - Fold 0 (`C=0.05, penalty=l2, corr=None`): **`0.979592`** (`y_score` `[0.0592, 0.9988]`)
  - Fold 1 (`C=0.10, penalty=l2, corr=0.98`): **`0.816327`** (`y_score` `[0.0318, 0.9307]`)
  - Fold 2 (`C=0.05, penalty=l2, corr=0.98`): **`0.895833`** (`y_score` `[0.0175, 0.9963]`)
  - Fold 3 (`C=0.50, penalty=l1, corr=None`): **`1.000000`** (`y_score` `[0.0827, 0.9995]`)
  - Fold 4 (`C=0.10, penalty=l1, corr=None`): **`1.000000`** (`y_score` `[0.2106, 0.7368]`)
- **Fold-Wise Mean ± SD:** **`0.938350 ± 0.080622`** (`0.9384` reported as `Outer ROC-AUC` in Prompt 7A `experiment_results.csv` and `ETDD70_MODEL_TRAINING_REPORT.md`).
- **Pooled OOF ROC-AUC (`N=70`):** **`0.918367`** (`0.9184` reported as `Pooled OOF ROC-AUC` in Prompt 7A `experiment_results.csv` and `stat_bootstrap_cis.csv`).
- **Cause of `-0.0200` Difference:** Purely fold-wise vs. pooled aggregation across heterogeneous fold probability scales. In Fold 4, L1 `C=0.1` compressed scores into `[0.2106, 0.7368]` (perfect `1.0000` within-fold ranking), so pooling `N=70` scores ranks Fold 4 positives (`~0.40–0.74`) against higher-scoring Fold 0–3 false positives (`up to 0.9307`). Both metrics are mathematically exact; no correction to existing results is needed.

---

## 2. Leakage, Statistical, Permutation & Explainability Audits

| Audit Area | Verification Result | Key Evidence |
| :--- | :---: | :--- |
| **Fold-Local Preprocessing (`7A/8B`)** | **PASS** | `SimpleImputer`, `VarianceThreshold(0.0)`, `CorrelationThresholdFilter`, `StandardScaler`, and `InFoldTopKSelector` sit inside sklearn `Pipeline`s fitted solely on training folds (`split_manifest.json`). |
| **Participant Separation (`7A/8A/8B`)** | **PASS** | `0` train/test overlap; `70` unique OOF predictions per configuration; identical outer splits across Prompts 7A, 8A, and 8B. |
| **Statistical Evaluation (`8B`)** | **PASS** | `2,000` class-stratified (`35/35`) participant bootstrap resamples, `5,000` paired Brier sign-flip permutations, exact McNemar (`binomtest`), Holm–Bonferroni across `17` comparisons. |
| **Label Permutation Pilot (`8A`)** | **PASS (Preliminary)** | `20/20` valid permutations (`0` failed), full `5×3` nested model-selection refit (`n_jobs=1`), null mean `0.4830 ± 0.0599` (max `0.6093`), pilot `p = 0.0476`; explicitly not claimed confirmatory. |
| **SHAP & Stability (`8A`)** | **PASS** | Fold-specific `LinearExplainer` (`X_tr_trans` background) & `TreeExplainer` (`RandomForest` Fold 4), exact `get_retained_feature_names` alignment (`96`/`80` → `99`), `30`-repeat outer-test `permutation_importance`, `7` collinear clusters documented. |

---

## 3. Protected Artifact Immutability Verification (SHA-256)

All Prompt 7A, 8A, and 8B artifacts remain bit-identical before and after Prompt 8C:

- `outputs/features/etdd70/feature_qc_and_leakage_audit.json`: `bc50bb6edd38113c`
- `outputs/experiments/etdd70_prompt7a/.../experiment_results.csv`: `ced438a7efbd80ef`
- `outputs/experiments/etdd70_prompt7a/.../fold_metrics.csv`: `ac4d8b07fa6a0fe7`
- `outputs/experiments/etdd70_prompt7a/.../oof_predictions.csv`: `5a7aeb765c9ccaf9`
- `outputs/experiments/etdd70_prompt7a/.../nested_model_selection_results.csv`: `9b88fd9af24a25ab`
- `outputs/experiments/etdd70_prompt7a/.../split_manifest.json`: `8d307d66bce9949c`
- `outputs/experiments/etdd70_prompt8a/shap_importance_by_fold.csv`: `f45d2b93e810d3c3`
- `outputs/experiments/etdd70_prompt8a/label_permutation_results.csv`: `b2e4bc3aa3f12d1e`
- `outputs/experiments/etdd70_prompt8a/prompt8a_manifest.json`: `60f9fadc31e4ca27`
- `outputs/experiments/etdd70_prompt8b/stat_bootstrap_cis.csv`: `1299b647716258a8`
- `outputs/experiments/etdd70_prompt8b/stat_paired_comparisons.csv`: `73db5abbd389fb92`
- `outputs/experiments/etdd70_prompt8b/prompt8b_manifest.json`: `d05ac7d8fc3fd805`
