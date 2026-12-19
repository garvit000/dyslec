# ETDD70 Prompt 8A Validation Report

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Primary Reference:** `E4_combined_3task` Nested Model Selection (`0.8345 ± 0.1517` Balanced Accuracy)

---

## 1. Consolidated Summary & Answers to Section 7 Questions

1. **Which eye-tracking features contribute most consistently?**
   Across both `E4` nested selection and `E4` fixed `LogisticRegression`, reading speed (`T4_reading_speed_aoi_per_sec` [`4/5` top-15 SHAP, `+0.0386` perm drop], `T1_reading_speed_aoi_per_sec` [`5/5` top-15 SHAP]), regressive saccade patterns (`T4_backward_sacc_prop` [`4/5` top-10 SHAP & `4/5` top-10 perm, `+0.0237`], `T4_ratio_progress_regress` [`4/5` top-15 SHAP], `T4_subline_mean_revisits`, `T4_n_regress_trial`), and fixation/saccade durations (`T5_median_fix_dur_ms`, `T4_median_sacc_dur_ms`) were the most recurrent predictive contributors.
2. **Are meaningful-text (`T4`) task features influential?**
   **Yes.** `T4_Meaningful_Text` accounted for the highest mean normalized SHAP share in both `E4` nested selection (`0.3808 ± 0.1613`) and `E4` fixed `LogisticRegression` (`0.3889 ± 0.1501`), concordant with Prompt 8B's task ablation (`T4` `0.8470` vs `T5` `0.8101` and `T1` `0.7990`).
3. **Are feature importance rankings stable across folds?**
   **Moderately stable (`Spearman ρ = 0.4318` fixed LR, `0.3572` nested selection; Top-15 SHAP Jaccard `0.3768` / `0.3089`).** Fold switching (`Fold 4` choosing `RandomForest`) and collinear feature redundancy limit rank stability at `N=70`.
4. **Do held-out permutation results agree with SHAP findings?**
   **Yes, for balanced accuracy drops (`ρ = 0.6788` fixed LR; `ρ = 0.5044` nested selection).** Both identify `T4_reading_speed_aoi_per_sec`, `T4_backward_sacc_prop`, `T1_reading_speed_aoi_per_sec`, `T4_ratio_progress_regress`, and `T4_subline_mean_revisits` among the top predictors.
5. **Does the participant-level label permutation test provide evidence against chance-level performance?**
   **Preliminary pilot evidence (`0/20` null runs ≥ `0.8345`; null mean `0.4830 ± 0.0599`, max `0.6093`, pilot `p = 0.0476`).** No formal significance claim is made from `N=20` pilot permutations; full `1,000`-permutation confirmation requires parallel HPC/cloud compute (`>33–65 h` serially at `n_jobs=1`), and the finding aligns with Prompt 8B's `E4` vs `DummyClassifier` exact McNemar test (`p_holm = 0.0081`).
6. **What limitations arise from only `70` participants?**
   Wide `95%` CIs (`0.7429–0.9143` pooled bal. acc), sensitivity of `14`-subject test folds to `1–2` participants, model-family switching instability (`Fold 4 RF`), and limited power for fine-grained feature ranking.
7. **How do correlated predictors affect interpretation?**
   Seven training-fold collinear clusters (`|r| >= 0.90`, up to `27` features in `Cluster 2`) prevent treating single features as independent contributors; SHAP and permutation importance split or shift across redundant duration, count, and regression proxies.

**Strict Epistemic Distinction:** Predictive importance (SHAP / held-out permutation drop), statistical association (McNemar / permutation tests), and causal mechanism are **never** interchangeable. None of these results establish clinical diagnostic readiness, causal neuro-ocular mechanisms, or generalisation beyond Czech 9–10-year-old readers.

---

## 2. Artifact Preservation, Storage & Reproducibility

- **Prompt 7A & Prompt 8B Immutability (SHA-256 verified before and after Prompt 8A):**
  - `7A` `experiment_results.csv`: `ced438a7efbd80ef` | `nested_model_selection_results.csv`: `9b88fd9af24a25ab` | `split_manifest.json`: `8d307d66bce9949c`
  - `8B` `prompt8b_manifest.json`: `d05ac7d8fc3fd805` | `stat_bootstrap_cis.csv`: `1299b647716258a8` | `stat_paired_comparisons.csv`: `73db5abbd389fb92`
- **Prompt 8A Outputs (`outputs/experiments/etdd70_prompt8a/`, total `1.188 MB`; `14.48 GB` free disk remaining):**
  - CSV/JSON: `shap_importance_by_fold.csv`, `shap_participant_explanations.csv`, `shap_task_shares.csv`, `shap_values_oof.csv`, `heldout_permutation_importance_by_fold.csv`, `stability_summary_metrics.csv`, `feature_importance_summary.csv`, `collinear_feature_clusters.csv`, `label_permutation_results.csv`, `label_permutation_summary.json`, `prompt8a_manifest.json`
  - Plots (`plots/`): `shap_beeswarm_e4_logreg.png`, `shap_summary_e4.png`, `heldout_permutation_importance_e4.png`, `feature_importance_stability_e4.png`, `label_permutation_null_distribution.png`
- **Runtimes:** Experiments A + B: `668.944 s` (`11.15 min`). Experiment C (`20`-permutation pilot): `79,494.488 s` wall-clock (`22h 05m` including host sleep).
