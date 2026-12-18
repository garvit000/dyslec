# ETDD70 Prompt 8B Consolidated Evaluation Report

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Track:** Track A (Complementary Behavioural Eye-Tracking; `ds003126` neuroimaging remains primary; `taran_2024` remains `BLOCKED_PENDING_PERMISSION`)  
**Date:** 2026-12-18 | **Random Seed:** `42` | **Prompt 8A Status:** **NOT YET EXECUTED / PENDING**

---

## 1. Research Question
Are the `ETDD70` Prompt 7A eye-tracking classification findings robust to baseline simplification, reading-task ablation, fold-local feature reduction, preprocessing perturbations, calibration checks, and participant-level statistical uncertainty?

## 2. Dataset and Participant Details
- **Cohort:** `70` unique `ETDD70` participants (`35` dyslexic = `1`, `35` non-dyslexic = `0`), verified against `etdd70_labels.parquet`.
- **Primary Artifacts Preserved Unchanged:** All Prompt 7A artifacts (`experiment_results.csv`, `split_manifest.json`, `nested_model_selection_results.csv`, `oof_predictions.csv`) were SHA-256 verified before and after Prompt 8B (`ced438a7efbd80ef`, `8d307d66bce9949c`, `9b88fd9af24a25ab`, `5a7aeb765c9ccaf9`).
- **Prompt 8A Status:** Repository inspection confirmed no Prompt 8A SHAP or label-permutation-test outputs exist yet; Prompt 8A is accurately recorded as incomplete/pending without fabricating values.

## 3. Experimental Methodology & 4. Exact Feature Sets & 5. Cross-Validation Design
All Prompt 8B experiments (`A`: simple baselines `4/8/24` features; `B`: `7`-way task ablation `T1/T4/T5` `33/66/99` features; `C`: fold-local feature reduction `K=5,10,15,25` across `f_classif`, `mutual_info`, `l1_logreg`; `D`: OFAT preprocessing sensitivity, learning curves, and calibration) reused the exact Prompt 7A `5 × 3` `StratifiedGroupKFold` outer splits (`56` train / `14` test per fold) serially (`n_jobs=1`), fitting every transformer strictly inside training folds.

## 6. Consolidated Comparison Across Prompt 7A and Prompt 8B

| Analysis Tier | Experiment / Model | Features | Outer Bal. Acc (Mean ± SD) | Pooled Bal. Acc (95% CI) | Pooled ROC-AUC (95% CI) | Brier Score |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Primary Analysis (7A)** | **`E4` Nested Model Selection** | `99` | **`0.8345 ± 0.1517`** | `0.8286 (0.7429–0.9143)` | `0.8759 (0.7886–0.9510)` | `0.1407` |
| **Secondary Reference (7A)** | `E4` Fixed `LogisticRegression` | `99` | `0.8762 ± 0.0877` | `0.8714 (0.8000–0.9429)` | `0.9184 (0.8424–0.9780)` | `0.1184` |
| **Secondary Reference (7A)** | `E4` `SVM` / `XGB` / `LGBM` / `RF` | `99` | `0.8234 / 0.7948 / 0.7694 / 0.7538` | `0.7429–0.8143` | `0.8314–0.8865` | `0.128–0.165` |
| **Chance Baseline (7A)** | `E4` `DummyClassifier` | `99` | `0.5206 ± 0.0393` | `0.5286 (0.4143–0.6429)` | `0.5286 (0.4143–0.6429)` | `0.4714` |
| **Exp A (Baseline)** | `A1_t4_core_4` (`fixed_lr_C1` / `tuned_lr`) | `4` | `0.8581 ± 0.0854` / `0.8272 ± 0.0572` | `0.8429` / `0.8143` | `0.9216` / `0.8767` | `— / 0.1479` |
| **Exp A (Baseline)** | `A3_3task_classic_24` (`tuned_lr`) | `24` | `0.8794 ± 0.0904` | `0.8714 (0.7996–0.9429)` | `0.9192 (0.8465–0.9771)` | `0.1123` |
| **Exp B (Task Ablation)** | `T4` only (Nested Sel. / `XGB`) | `33` | `0.8470 ± 0.1219` / `0.8835 ± 0.0824` | `0.8286` / `0.8714` | `0.8984` / `0.8841` | `— / 0.1263` |
| **Exp B (Task Ablation)** | `T1+T4` / `T4+T5` / `T1+T5` (Nested Sel.) | `66` | `0.8544 / 0.8526 / 0.7972` | `0.8429 / 0.8429 / 0.7857` | `0.9012 / 0.8841 / 0.8343` | — |
| **Exp C (Feature Red.)** | `f_classif k=5` (`LR`) / `l1_logreg k=15` (`LR`) | `5 / 15` | `0.8619 ± 0.0828` / `0.8637 ± 0.1346` | `0.8571` / `0.8571` | `0.9216` / `0.9363` | `— / 0.1065` |
| **Exp C (Exploratory Peak)** | `l1_logreg k=10` (`SVM`, `Jaccard=0.35`) | `10` | `0.9196 ± 0.0911` | `0.9143` | `0.8947` | — |
| **Exp D (Robustness)** | `E4` `LR` `corr=none` / `0.95` / `scaler=none` | `99` | `0.8929` / `0.8817` / `0.7540` | `0.8857` / `0.8714` / `0.7429` | `0.9429` / `0.9486` / `0.8286` | — |
| **Prompt 8A (Pending)** | SHAP & Label Permutation Testing | `—` | *Incomplete / Pending* | *Pending* | *Pending* | *Pending* |

## 7. Statistical Limitations & 8. Direct Answers to Research Interpretation Questions

1. **Are the existing `ETDD70` results robust?** **Partially.** Signal significantly exceeds chance (`p_mcnemar_holm <= 0.0081`), and linear/regularised models consistently achieve `~0.83–0.88` balanced accuracy (`0.88–0.94` pooled ROC-AUC). However, `N=70` yields wide `95%` CIs (`0.74–0.91` for `E4` nested selection) and notable fold-to-fold variance (`±0.09–0.15` SD).
2. **Do all three reading tasks contribute useful information?** **`T4` (Meaningful Text) is clearly the strongest single contributor** (`0.8470` nested vs `T5` `0.8101` and `T1` `0.7990`), and every `T4`-containing subset (`T4`, `T1+T4`, `T4+T5`, `E4`) outperforms `T1`, `T5`, and `T1+T5`. Adding `T1` or `T5` to `T4` improves specificity (`0.8762 -> 0.9159`), though differences are not statistically significant at `N=70`.
3. **Can fewer features produce comparable performance?** **Yes.** `5` (`f_classif`, `0.8619`) to `15` (`l1_logreg`, `0.8637`, Brier `0.1065`) in-fold-selected features match `99`-feature `E4` (`p_mcnemar=1.000`), though feature-set stability is only moderate below `K=25` (`Jaccard 0.25–0.58` for `K <= 15`, `0.63–0.72` at `K=25`).
4. **Do simple interpretable models perform competitively?** **Yes.** A `4`-feature `T4` logistic baseline (`0.8581`) and a `24`-feature classic reading-behaviour baseline (`0.8794`) match or exceed complex `E4` models (`0.7538–0.8345`). Complex nonlinear models do **not** provide a demonstrated advantage here.
5. **Are the results sensitive to preprocessing choices?** **Sensitive to feature scaling; moderately sensitive to correlation pruning; invariant to imputer choice on `0`-NaN `E4`.** Removing scaling drops `LR` by `9.4` points (`0.8476 -> 0.7540`), and `RobustScaler` degrades both `LR` and `SVM`. In-fold `CalibratedClassifierCV` on `N=56` folds worsens Brier score (`0.1184 -> 0.1340/0.1358`).
6. **Is the current model-selection procedure sufficiently reliable?** **Adequate as an unbiased benchmark, but noisy at `N=56` per training fold.** Inner CV (`0.8882`) exhibits `+0.0537` selection optimism over outer test (`0.8345`) because Fold 4 chose `random_forest` (`0.6042` test) over `logistic_regression` (`0.8125` test). Fixed regularised `LogisticRegression` (`0.8762 ± 0.0877`) was more stable than switching across 5 families per fold.
7. **What are the main limitations caused by the small sample size?** Wide `15–20` percentage-point CIs, underpowered pairwise hypothesis tests (no non-dummy comparison passes Holm–Bonferroni `p < 0.05`), moderate feature-selection instability (`K <= 15`), fold-to-fold hyperparameter drift, and flat learning curves above `N_train=32`.
8. **Which results are suitable for inclusion in a research paper?** Prespecified `E4` nested model selection (`0.8345 ± 0.1517`, 95% pooled CI `[0.7429, 0.9143]`), `E4` fixed `LogisticRegression` (`0.8762 ± 0.0877`), simple reading baselines (`A1`/`A3`), the `7`-way task ablation, in-fold feature reduction stability curves, and calibration/bootstrap CIs—strictly framed as complementary Czech-language behavioural results without clinical claims, causal claims, or cross-language generalisation.
9. **What additional experiments are necessary before making stronger claims?** Executing **Prompt 8A** (participant-level label permutation testing of the full nested selection pipeline and out-of-fold SHAP stability), evaluating **Track B (`ds003126`)** neuroimaging once HPC/cloud preprocessing is approved, and performing independent external cohort validation.

## 9. Reproducibility Information
- **Config & Runner:** `configs/training/etdd70_prompt8b.yaml`, `scripts/run_etdd70_prompt8b.py`
- **Outputs (`1.446 MB`):** `outputs/experiments/etdd70_prompt8b/` (`exp_{a,b,c,d}_*.csv`, `stat_*.csv`, `plots/*.png`, `prompt8b_manifest.json`)
- **Remaining Free Disk Space:** `17.38 GB`
