# ETDD70 Task Ablation Report (Experiment B — Prompt 8B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-18 | **Random Seed:** `42` | **Label:** Exploratory Ablation Analysis (Not Independent External Validation)

---

## 1. Research Question
How much predictive signal does each reading task (`T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text`) contribute individually and in two- or three-task combinations?

## 2. Dataset and Participant Details
- **Cohort:** `70` `ETDD70` participants (`35` dyslexic, `35` non-dyslexic), identical across all `7` task combinations.
- **Tasks:** `T1` (`33` features, syllables), `T4` (`33` features, meaningful text), `T5` (`33` features, pseudo-text).

## 3. Experimental Methodology
All `7` combinations (`T1`, `T4`, `T5`, `T1+T4`, `T1+T5`, `T4+T5`, `T1+T4+T5`) were evaluated across the `5` candidate model families (`logistic_regression`, `svm`, `random_forest`, `xgboost`, `lightgbm`) plus fold-wise inner-CV `nested_model_selection`. Single-task (`T1`, `T4`, `T5`) and full 3-task (`T1+T4+T5`) per-family results were reused verbatim from verified Prompt 7A outputs; the three 2-task combinations (`T1+T4`, `T1+T5`, `T4+T5`) were executed serially (`n_jobs=1`) using identical pipelines and inner search spaces (`randomized_n_iter=24`).

## 4. Exact Feature Sets
- `T1` (`33`), `T4` (`33`), `T5` (`33`)
- `T1+T4` (`66`), `T1+T5` (`66`), `T4+T5` (`66`)
- `T1+T4+T5` (`99`, identical to `E4_combined_3task`)

## 5. Cross-Validation Design
Identical `5 × 3` `StratifiedGroupKFold` outer and inner splits from Prompt 7A (`split_manifest.json`, `random_seed=42`). All imputation, `VarianceThreshold(0.0)`, `CorrelationThresholdFilter`, `StandardScaler`, and inner-CV hyperparameter/model selection occurred strictly inside training folds.

## 6. Results
Source: `outputs/experiments/etdd70_prompt8b/exp_b_task_ablation_summary.csv` (see figure `outputs/experiments/etdd70_prompt8b/plots/task_ablation_comparison.png`).

### 6.1 Nested Model Selection & Top Fixed-Family Summary Across All 7 Combinations

| Task Combination | Features | Nested Model Sel. Bal. Acc (Mean ± SD) | Nested Sel. ROC-AUC / PR-AUC | Nested Sel. Pooled Bal. Acc | `logistic_regression` Bal. Acc (Mean ± SD) | `svm` Bal. Acc | `random_forest` Bal. Acc | `xgboost` Bal. Acc | `lightgbm` Bal. Acc |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `T1` | `33` | `0.7990 ± 0.0922` | `0.8883 / 0.9278` | `0.7857` | `0.7823 ± 0.1206` | `0.8032` | `0.8095` | `0.8077` | `0.7698` |
| `T4` | `33` | `0.8470 ± 0.1219` | `0.9363 / 0.9385` | `0.8286` | `0.8359 ± 0.1259` | `0.8345` | `0.7986` | `0.8835` | `0.8028` |
| `T5` | `33` | `0.8101 ± 0.1147` | `0.8888 / 0.9218` | `0.8000` | `0.8226 ± 0.1005` | `0.8244` | `0.8250` | `0.8208` | `0.7940` |
| `T1+T4` | `66` | `0.8544 ± 0.1320` | `0.9420 / 0.9601` | `0.8429` | `0.8821 ± 0.1168` | `0.8258` | `0.7823` | `0.8276` | `0.7694` |
| `T1+T5` | `66` | `0.7972 ± 0.1463` | `0.8639 / 0.9008` | `0.7857` | `0.7704 ± 0.1163` | `0.8226` | `0.7792` | `0.8060` | `0.7792` |
| `T4+T5` | `66` | `0.8526 ± 0.0775` | `0.9012 / 0.9191` | `0.8429` | `0.8567 ± 0.0861` | `0.8567` | `0.7972` | `0.8383` | `0.8129` |
| **`T1+T4+T5` (`E4` Ref.)** | **`99`** | **`0.8345 ± 0.1517`** | **`0.9050 / 0.9342`** | **`0.8286`** | **`0.8762 ± 0.0877`** | `0.8234` | `0.7538` | `0.7948` | `0.7694` |

### 6.2 Detailed Sensitivity, Specificity, F1 & MCC for `nested_model_selection`

| Combination | Sensitivity | Specificity | F1 | MCC | Pooled ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `T1` | `0.7964` | `0.8016` | `0.7756` | `0.6200` | `0.8229` |
| `T4` | `0.8179` | `0.8762` | `0.8034` | `0.7082` | `0.8984` |
| `T5` | `0.7393` | `0.8810` | `0.7829` | `0.6369` | `0.8653` |
| `T1+T4` | `0.7929` | `0.9159` | `0.8302` | `0.7065` | `0.9012` |
| `T1+T5` | `0.7643` | `0.8302` | `0.7723` | `0.5959` | `0.8343` |
| `T4+T5` | `0.7893` | `0.9159` | `0.8341` | `0.7054` | `0.8841` |
| `T1+T4+T5` (`E4`) | `0.7643` | `0.9048` | `0.8135` | `0.6760` | `0.8759` |

## 7. Statistical Limitations
At `N=70`, paired McNemar/permutation comparisons between `E4` `LogisticRegression` and single-task `LogisticRegression` (`E1_T1`: `p_mcnemar_exact=0.0923`, `E2_T4`: `0.3438`, `E3_T5`: `0.1250`) were non-significant after Holm–Bonferroni correction (`p=1.000`). Small outer folds (`14` participants) cause `±0.07`–`0.15` SD across folds.

## 8. Interpretation
1. **`T4` (Meaningful Text) is the primary driver of discrimination:** Every combination containing `T4` (`T4`, `T1+T4`, `T4+T5`, `T1+T4+T5`) outperformed every `T4`-absent combination (`T1`, `T5`, `T1+T5`) under `nested_model_selection` (`0.8345–0.8544` vs `0.7972–0.8101`).
2. **Complementary value of `T1` and `T5`:** Adding `T1` or `T5` to `T4` (`T1+T4` `0.8544`, `T4+T5` `0.8526`) slightly stabilized specificity (`0.9159` vs `0.8762` for `T4` alone), while `T4+T5` achieved the lowest fold SD (`0.0775`) among nested selection runs. However, moving from `66` features (`T1+T4` / `T4+T5`) to `99` features (`T1+T4+T5`) did not improve nested selection (`0.8345`), reflecting higher variance in high-dimensional tree selection.
3. **No Post-Hoc Redefinition:** Although `T1+T4` (`0.8544` nested, `0.8821` LR) slightly exceeded `E4` (`0.8345` nested), this is an exploratory ablation finding and does not replace the prespecified `E4` primary result.

## 9. Reproducibility Information
- **Code:** `src/dyslec/experiments/prompt8b/experiments_ab.py` (`run_experiment_b_task_ablation`)
- **Outputs:** `outputs/experiments/etdd70_prompt8b/exp_b_task_ablation_{summary,folds,oof}.csv`
