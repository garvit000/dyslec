# ETDD70 Feature Importance Stability Report (Experiment B — Prompt 8A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Outer Folds:** `5` (`14` held-out test participants/fold) | **Permutation Repeats:** `30` per fold

---

## 1. Cross-Fold Stability & SHAP-vs-Permutation Agreement

Sources: `outputs/experiments/etdd70_prompt8a/stability_summary_metrics.csv`, `feature_importance_summary.csv`, `plots/feature_importance_stability_e4.png`, `plots/heldout_permutation_importance_e4.png`.

| Track | SHAP Pairwise Spearman (Mean ± SD) | Perm. Pairwise Spearman (Mean ± SD) | SHAP vs. Perm. Bal. Acc Spearman | SHAP vs. Perm. ROC-AUC Spearman | SHAP Top-10 / Top-15 / Top-20 Jaccard | Perm. Top-10 / Top-15 / Top-20 Jaccard |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E4` Nested Model Selection** | `0.3572 ± 0.2028` | `0.2016 ± 0.2302` | **`0.5044`** | `-0.1176` | `0.2222 / 0.3089 / 0.2963` | `0.1696 / 0.2343 / 0.2620` |
| **`E4` Fixed `LogisticRegression`** | **`0.4318 ± 0.1330`** | **`0.3173 ± 0.1168`** | **`0.6788`** | `-0.3937` | `0.2938 / 0.3768 / 0.3828` | `0.1711 / 0.2625 / 0.2848` |

### Key Stability Observations
1. **Moderate Cross-Fold Stability:** With `56` outer training participants and `99` correlated features, cross-fold rank correlation is moderate (`ρ = 0.4318` for fixed `LogisticRegression`, dropping to `0.3572` in primary nested selection because Fold 4 switched to `RandomForest`). Top-15 SHAP Jaccard (`0.3089–0.3768`) confirms that no single fold's ranking can be treated as a universal feature hierarchy.
2. **SHAP vs. Held-Out Permutation Importance Agreement:** On **balanced accuracy drops**, held-out permutation importance agrees moderately-to-strongly with SHAP (`ρ = 0.5044` primary nested, `ρ = 0.6788` fixed `LogisticRegression`). By contrast, single-feature **ROC-AUC** permutation drops are noisy (`ρ = -0.1176` / `-0.3937`) because permuting one feature inside a collinear cluster on `N=14` test subjects leaves correlated surrogates intact and alters rank ties minimally.

---

## 2. Held-Out Permutation Importance Top Features (Outer Test Folds Only)

| Feature | Task | Nested Sel. Perm. Bal. Acc Drop (Mean ± SD) | Nested Top-10 Perm. Freq (`/5`) | Fixed LogReg Perm. Bal. Acc Drop (Mean ± SD) | Fixed LogReg Top-15 SHAP Freq |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `T4_reading_speed_aoi_per_sec` | `T4` | **`+0.0386 ± 0.0689`** | `2/5` | **`+0.0465 ± 0.0655`** | `5/5` |
| `T4_backward_sacc_prop` | `T4` | **`+0.0237 ± 0.0171`** | **`4/5`** | **`+0.0237 ± 0.0171`** | **`5/5`** |
| `T1_reading_speed_aoi_per_sec` | `T1` | `+0.0198 ± 0.0336` | `1/5` | `+0.0378 ± 0.0429` | **`5/5`** |
| `T4_ratio_progress_regress` | `T4` | `+0.0180 ± 0.0270` | `2/5` | `+0.0180 ± 0.0270` | `4/5` |
| `T4_subline_mean_revisits` | `T4` | `+0.0177 ± 0.0194` | `3/5` | `+0.0177 ± 0.0194` | `3/5` |
| `T4_median_sacc_dur_ms` | `T4` | `+0.0149 ± 0.0218` | `3/5` | `+0.0149 ± 0.0218` | `3/5` |
| `T4_n_regress_trial` | `T4` | `+0.0110 ± 0.0112` | `3/5` | `+0.0110 ± 0.0112` | `4/5` |

---

## 3. Impact of Collinear Feature Clusters (`|r| >= 0.90` Inside Training Folds)

Source: `outputs/experiments/etdd70_prompt8a/collinear_feature_clusters.csv` (`7` training-fold clusters identified):
- **Cluster 2 (`27` features):** Combines `T1` and `T4` reading speed, trial dwell time, fixation count, total fixation duration, and AOI dwell measures.
- **Cluster 7 (`17` features):** Analogous `T5` pseudo-text duration, count, and reading-speed block.
- **Clusters 3 & 6 (`3` features each):** `n_regress_trial`, `n_within_line_regress_trial`, and `subline_mean_revisits` within `T1` and `T4` (`n_regress == n_within_line_regress` because between-line regressions are constant `0`).
- **Clusters 1, 4, 5 (`2` features each):** `T1_n_fix_trial`/`T1_n_sacc_trial`, `T4/T5_mean_fix_disp_y`, and `T4_mean/median_sacc_ampl_px`.

**Consequence for Interpretation:** Because predictors within Clusters 2, 3, 6, and 7 share `|r| >= 0.90`, **correlated features do not have independent effects**. Conditional permutation importance (single-column shuffling) underestimates the total importance of redundant duration/count variables, and L1/L2 or correlation-pruning splits weight across equivalent proxies (`T4_n_regress_trial` vs `T4_subline_mean_revisits`; `T1_reading_speed` vs `T1_dwell_time`), explaining moderate Jaccard overlap (`0.22–0.38`).
