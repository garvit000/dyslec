# ETDD70 Prompt 8B Final Consistency Audit

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Audit Date:** 2026-12-19 | **Base Commit:** `8e9bc50` | **Status:** **PASSED (No Reruns Required; Zero Implementation Errors Detected)**

---

## 1. Audit Item 1 — `E4` Logistic Regression ROC-AUC: `0.9384` vs. `0.9184`

**Finding:** There is **no computational error or inconsistency** between Prompt 7A and Prompt 8B. Both numbers appear identically in Prompt 7A (`outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/experiment_results.csv`, [ETDD70_MODEL_TRAINING_REPORT.md](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/ETDD70_MODEL_TRAINING_REPORT.md#L74)) and Prompt 8B (`outputs/experiments/etdd70_prompt8b/stat_bootstrap_cis.csv`), representing **two distinct, standard CV aggregation definitions**:

1. **Macro-Averaged Outer-Fold ROC-AUC (`outer_roc_auc_mean` = `0.938350` → `0.9384`):**
   - Computed in `ETDD70TrainingRunner._summarize_configuration` (`src/dyslec/experiments/etdd70_runner.py`) as the unweighted arithmetic mean of the five per-fold `roc_auc_score(y_te, y_score)` values (`fold_metrics.csv`):
     - Fold 0 (`C=0.05, l2, corr=None`): `0.979592` (`y_score` range `[0.0592, 0.9988]`)
     - Fold 1 (`C=0.10, l2, corr=0.98`): `0.816327` (`y_score` range `[0.0318, 0.9307]`)
     - Fold 2 (`C=0.05, l2, corr=0.98`): `0.895833` (`y_score` range `[0.0175, 0.9963]`)
     - Fold 3 (`C=0.50, l1, corr=None`): `1.000000` (`y_score` range `[0.0827, 0.9995]`)
     - Fold 4 (`C=0.10, l1, corr=None`): `1.000000` (`y_score` range `[0.2106, 0.7368]`)
     - Mean: `(0.979592 + 0.816327 + 0.895833 + 1.000000 + 1.000000) / 5 = 0.938350`.
2. **Pooled Out-of-Fold ROC-AUC (`pooled_oof_roc_auc` = `0.918367` → `0.9184`):**
   - Computed in both Prompt 7A (`experiment_results.csv`, `roc_curves_e4.png`) and Prompt 8B (`stat_bootstrap_cis.csv` `roc_auc_point`) by concatenating all `N=70` OOF `(y_true, y_score)` pairs from `oof_predictions.csv` and evaluating `roc_auc_score` globally across all `70` participants.
   - **Mathematical Cause of Difference (`-0.0200`):** ROC-AUC depends strictly on pairwise probability ranks. In Fold 4, stronger L1 regularisation (`C=0.1`) compressed predicted probabilities into `[0.2106, 0.7368]` (perfect `1.0000` *within-fold* separation, though compressed near `0.5`). When pooled across all `5` folds, Fold 4 positive cases with probabilities around `~0.40–0.74` are ranked against misclassified or high-scoring negative cases from Folds 0–3 (whose scores span up to `0.9307`), reducing pooled concordance relative to the within-fold mean.

---

## 2. Audit Item 2 — Fold-Local Feature Selection & Zero Outer-Test Leakage

**Verified via code inspection and output audit:**
- **Code Path ([experiment_c.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/experiments/prompt8b/experiment_c.py#L28-L65), [experiment_c.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/experiments/prompt8b/experiment_c.py#L196-L214)):**
  - `InFoldTopKSelector` (`f_classif`, `mutual_info`, `l1_logreg`) sits *inside* the `Pipeline` passed to `GridSearchCV`/`RandomizedSearchCV` alongside `SimpleImputer(median)`, `VarianceThreshold(0.0)`, and `CorrelationThresholdFilter(0.98)`.
  - Thus, feature ranking and selection are fitted **exclusively on inner training folds** during tuning and re-fitted on the `56`-participant outer training fold before transforming the `14` outer test participants (`X_te` is never passed to `fit` or `fit_transform`).
- **Output Verification (`exp_c_feature_reduction_folds.csv` & `exp_c_feature_reduction_oof.csv`):**
  - `180 / 180` fold runs (`36` configurations × `5` folds) matched `n_features_selected == k_requested` (`5, 10, 15, 25`).
  - Cross-fold Jaccard similarity varied from `0.2496` to `0.7171` across folds, confirming fold-specific selection rather than any global pre-CV ranking.
  - `exp_a_baselines_oof.csv`, `exp_b_task_ablation_oof.csv`, and `exp_c_feature_reduction_oof.csv` each contain `70` unique `subject_id`s with `0` fold-assignment mismatches against Prompt 7A `split_manifest.json`.
- **Unit Guard ([test_etdd70_prompt8b.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/tests/unit/test_etdd70_prompt8b.py#L20-L38)):** Verified adversarial test-fold perturbations leave `InFoldTopKSelector` masks bit-identical.

---

## 3. Audit Item 3 — Participant-Level Paired Statistical Tests & Stratified Bootstrap

**Verified via code inspection ([stats_and_plots.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/experiments/prompt8b/stats_and_plots.py#L21-L162)) and output verification (`stat_bootstrap_cis.csv`, `stat_paired_comparisons.csv`):**
- **Stratified Participant Bootstrap (`B=2,000`, `seed=42`):** Resamples `35` dyslexic (`y=1`) and `35` non-dyslexic (`y=0`) participants independently with replacement from the `N=70` sorted OOF vector, preserving class balance in every resample. Verified all `18` evaluated models have `n_participants == 70` and every point estimate lies strictly inside its `[2.5%, 97.5%]` percentile CI.
- **Paired Tests (`17` comparisons, `N=70` aligned by `subject_id.astype(str)`):**
  - Exact two-sided McNemar test (`scipy.stats.binomtest`) on discordant binary prediction counts `(n_a_only, n_b_only)`.
  - Paired sign-flip permutation test (`B=5,000`) on participant-level Brier loss differences (`Brier_B − Brier_A`).
  - Holm–Bonferroni step-down adjustment (`holm_bonferroni`) confirmed `p_holm >= p_raw` across all `17` comparisons.

---

## 4. Audit Item 4 — Learning Curves Strict Outer-Training Isolation

**Verified via code inspection ([experiment_d.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/experiments/prompt8b/experiment_d.py#L163-L211)) and output check (`exp_d_learning_curves.csv`):**
- For each outer fold `0..4`, `StratifiedShuffleSplit` subsamples `n_sub in [16, 24, 32, 40, 48, 56]` strictly from `X_tr_full = X_e4[fold.train_indices]` (`56` outer training participants).
- `SimpleImputer`, `VarianceThreshold`, `CorrelationThresholdFilter`, `StandardScaler` (for LR), and the classifier fit **only** on the `n_sub` training-subset participants (`X_sub, y_sub`) and evaluate on the untouched `14` outer test participants (`X_te, y_te`).
- Outer test participants never enter subsampling, preprocessing, or fitting at any sample size.

---

## 5. Audit Item 5 — Prompt 7A Artifact Immutability Checksums

Verified SHA-256 digests of all Prompt 7A artifacts under `outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/` remain bit-identical to their pre-Prompt 8B state:

| Artifact | Size (bytes) | SHA-256 Prefix | Status |
| :--- | :---: | :--- | :--- |
| `experiment_results.csv` | `24,851` | `ced438a7efbd80ef...` | Unchanged |
| `fold_metrics.csv` | `87,124` | `ac4d8b07fa6a0fe7...` | Unchanged |
| `hyperparameter_search_results.csv` | `979,509` | `a009bb4150cf464d...` | Unchanged |
| `oof_predictions.csv` | `278,107` | `5a7aeb765c9ccaf9...` | Unchanged |
| `nested_model_selection_results.csv` | `3,400` | `9b88fd9af24a25ab...` | Unchanged |
| `nested_model_selection_oof.csv` | `11,127` | `a1bb34391e14a295...` | Unchanged |
| `split_manifest.json` | `6,913` | `8d307d66bce9949c...` | Unchanged |
| `manifest.json` | `1,327` | `1f7756049315db2a...` | Unchanged |
| `reproducibility_manifest.json` | `1,167` | `9b2d5acec4cd87ca...` | Unchanged |

---

## 6. Conclusion

All five consistency checks pass without exception. No existing Prompt 7A or Prompt 8B results require recomputation. Repository is ready for **Prompt 8A** upon user approval.
