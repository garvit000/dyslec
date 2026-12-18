# ETDD70 Feature Reduction & Stability Report (Experiment C — Prompt 8B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-18 | **Random Seed:** `42` | **Base Feature Set:** `E4_combined_3task` (`99` features)

---

## 1. Research Question
Can compact feature subsets (`K in {5, 10, 15, 25}`) selected strictly inside training folds achieve performance comparable to—or more stable than—the full `99`-feature `E4` set, and how sensitive are results and feature rankings to the choice of selection algorithm?

## 2. Dataset and Participant Details
- **Cohort:** `70` unique `ETDD70` participants (`35` dyslexic, `35` non-dyslexic), `99` `E4` predictive features (`0` missing, `0` forbidden, `0` QC/pupil).

## 3. Experimental Methodology
Inside each outer training fold (`56` participants), a leak-free sklearn pipeline (`InFoldTopKSelector` inside `GridSearchCV`/`RandomizedSearchCV`) performed:
`SimpleImputer(median) -> VarianceThreshold(0.0) -> CorrelationThresholdFilter(0.98) -> InFoldTopKSelector(method, K) -> [StandardScaler for LR/SVM] -> Classifier`.
Three fold-local selectors (`f_classif`, `mutual_info`, `l1_logreg` with `C=0.5`) × `4` subset sizes (`K = 5, 10, 15, 25`) × `3` downstream models (`logistic_regression`, `svm`, `random_forest`) = `36` configurations. Cross-fold feature stability was quantified using pairwise **Jaccard similarity** and the **Kuncheva index** across the `5` outer training folds.

## 4. Exact Feature Sets
Input: all `99` features of `E4_combined_3task`. In each fold, `VarianceThreshold` removes the `3` constant `*_n_between_line_regress_trial` columns, `CorrelationThresholdFilter(0.98)` removes redundant collinear features (`|r| >= 0.98` inside the training fold), and `InFoldTopKSelector` retains `K` features strictly from training-fold rankings.

## 5. Cross-Validation Design
Identical Prompt 7A `5 × 3` `StratifiedGroupKFold` splits (`split_manifest.json`). Feature selection was re-fitted inside every inner CV fold during tuning and never exposed to outer test data.

## 6. Results
Source: `outputs/experiments/etdd70_prompt8b/exp_c_feature_reduction_summary.csv` and `exp_c_feature_stability.csv` (see figure `outputs/experiments/etdd70_prompt8b/plots/feature_reduction_comparison.png`).

### 6.1 Performance vs. Stability (`LogisticRegression` & `SVM` Across `K` and Selectors)

| Selector | `K` | Model | Bal. Acc (Mean ± SD) | ROC-AUC | PR-AUC | F1 | MCC | Pooled Bal. Acc / ROC-AUC | Mean Jaccard | Kuncheva Index |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| *Full `E4` Ref.* | `99` | `logistic_regression` | `0.8762 ± 0.0877` | `0.9384` | `0.9584` | `0.8673` | `0.7594` | `0.8714 / 0.9184` | — | — |
| *Full `E4` Ref.* | `99` | `nested_model_selection` | `0.8345 ± 0.1517` | `0.9050` | `0.9342` | `0.8135` | `0.6760` | `0.8286 / 0.8759` | — | — |
| `f_classif` | `5` | `logistic_regression` | `0.8619 ± 0.0828` | `0.9465` | `0.9630` | `0.8638` | `0.7353` | `0.8571 / 0.9216` | `0.5000` | `0.6419` |
| `f_classif` | `10` | `logistic_regression` | `0.8079 ± 0.0979` | `0.9302` | `0.9496` | `0.8035` | `0.6181` | `0.8000 / 0.8939` | `0.5788` | `0.6997` |
| `f_classif` | `15` | `logistic_regression` | `0.8190 ± 0.1286` | `0.9343` | `0.9553` | `0.8222` | `0.6440` | `0.8143 / 0.9037` | `0.5532` | `0.6543` |
| `f_classif` | `25` | `svm` | `0.8452 ± 0.1015` | `0.9258` | `0.9473` | `0.8467` | `0.6979` | `0.8429 / 0.9065` | `0.6923` | `0.7538` |
| `mutual_info` | `5` | `logistic_regression` | `0.8222 ± 0.0852` | `0.9300` | `0.9512` | `0.8040` | `0.6478` | `0.8143 / 0.8939` | `0.2496` | `0.3260` |
| `mutual_info` | `10` | `logistic_regression` | `0.8097 ± 0.0913` | `0.9343` | `0.9540` | `0.7940` | `0.6283` | `0.8000 / 0.8931` | `0.4452` | `0.5551` |
| `mutual_info` | `15` | `logistic_regression` | `0.8476 ± 0.0897` | `0.9508` | `0.9640` | `0.8427` | `0.7017` | `0.8429 / 0.9347` | `0.5253` | `0.6307` |
| `mutual_info` | `25` | `logistic_regression` | `0.8619 ± 0.0828` | `0.9548` | `0.9687` | `0.8541` | `0.7291` | `0.8571 / 0.9363` | `0.6314` | `0.6950` |
| `l1_logreg` | `5` | `svm` | `0.8250 ± 0.1552` | `0.9095` | `0.9267` | `0.7798` | `0.6760` | `0.8143 / 0.8988` | `0.3758` | `0.4734` |
| `l1_logreg` | `10` | `logistic_regression` | `0.8494 ± 0.1565` | `0.9508` | `0.9628` | `0.8417` | `0.7089` | `0.8429 / 0.9061` | `0.3516` | `0.4327` |
| `l1_logreg` | `10` | `svm` *(exploratory peak)* | `0.9196 ± 0.0911` | `0.9217` | `0.9466` | `0.9119` | `0.8387` | `0.9143 / 0.8947` | `0.3516` | `0.4327` |
| `l1_logreg` | `15` | `logistic_regression` | `0.8637 ± 0.1346` | `0.9630` | `0.9751` | `0.8512` | `0.7369` | `0.8571 / 0.9363` | `0.4378` | `0.5207` |
| `l1_logreg` | `15` | `svm` | `0.8942 ± 0.1099` | `0.9173` | `0.9498` | `0.8828` | `0.7811` | `0.8857 / 0.8971` | `0.4378` | `0.5207` |
| `l1_logreg` | `25` | `logistic_regression` | `0.8804 ± 0.1383` | `0.9588` | `0.9736` | `0.8629` | `0.7685` | `0.8714 / 0.9355` | `0.7171` | `0.7752` |

*(Across all `K` and selectors, `random_forest` remained lower at `0.7363–0.8369` balanced accuracy.)*

### 6.2 Most Consistently Selected Features Across All 5 Folds (`5/5` Folds)
- **`f_classif` (`K=5`):** `T1_reading_speed_aoi_per_sec`, `T4_reading_speed_aoi_per_sec`, `T5_reading_speed_aoi_per_sec` (`5/5` folds).
- **`f_classif` (`K=10`):** Above three plus `T5_fix_rate_hz`, `T5_std_fix_dur_ms`, `T5_sum_fix_dur_ms` (`5/5` folds).
- **`mutual_info` (`K=10`):** `T4_n_fix_trial`, `T4_reading_speed_aoi_per_sec`, `T5_reading_speed_aoi_per_sec`, `T5_sum_fix_dur_ms` (`5/5` folds).
- **`l1_logreg` (`K=15`):** `T1_n_fix_trial`, `T1_reading_speed_aoi_per_sec`, `T1_sum_fix_dur_ms` (`5/5` folds); `T4_backward_sacc_prop`, `T4_reading_speed_aoi_per_sec`, `T4_subline_mean_revisits`, `T5_median_fix_dur_ms`, `T5_mean_sacc_peak_vel` (`4/5` folds).

## 7. Statistical Limitations
Paired comparisons showed no statistically significant difference between full `99`-feature `E4` `LogisticRegression` and compact `l1_logreg` `k=15` (`p_mcnemar_exact=1.000`, pooled bal acc `0.8714` vs `0.8571`) or `k=10` (`p_mcnemar_exact=0.6250`, pooled `0.8714` vs `0.8429`). At `K=5–10`, fold stability is only moderate (`Jaccard 0.250–0.579`), so single-fold feature rankings cannot be treated as universal importance.

## 8. Interpretation
1. **Compact sets (`K=5–15`) match full `E4` performance:** `f_classif` (`K=5`) and `l1_logreg` (`K=15`) with `LogisticRegression` achieved `0.8619` and `0.8637` balanced accuracy (pooled ROC-AUC `0.9216` and `0.9363`), closely matching full `99`-feature `E4` (`0.8762` / `0.9184`) with far lower model complexity.
2. **Stability-performance trade-off:** `mutual_info` at `K=5` was unstable (`Jaccard=0.2496`), and the exploratory peak `l1_logreg` `K=10` + `svm` (`0.9196`) had `Jaccard=0.3516` (`Kuncheva=0.4327`). Stability became substantial only at `K=25` (`Jaccard=0.63–0.72`, `Kuncheva=0.70–0.78`).
3. **Exploratory Caution:** High scores at specific `(selector, K, model)` combinations are strictly exploratory and must not be cherry-picked as an unbiased performance claim.

## 9. Reproducibility Information
- **Code:** `src/dyslec/experiments/prompt8b/experiment_c.py` (`InFoldTopKSelector`, `run_experiment_c_feature_reduction`)
- **Outputs:** `outputs/experiments/etdd70_prompt8b/exp_c_feature_{reduction_summary,reduction_folds,reduction_oof,stability}.csv`
