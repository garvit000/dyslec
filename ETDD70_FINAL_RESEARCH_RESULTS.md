# ETDD70 Final Research Results (Track A — Complementary Behavioural Study)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Track Role:** Complementary Behavioural Eye-Tracking Benchmark (`ds003126` neuroimaging remains the primary research contribution)  
**Consolidated Date:** 2026-12-19 | **Verification Stage:** Prompt 8C

---

## A. Dataset
- **Source & Provenance:** `ETDD70` Child Eye-Tracking Dataset ([Zenodo Record 17513247](https://zenodo.org/records/17513247), verified 6 source files totaling `148.69 MB` raw; `840` real participant CSVs + `841` filtered macOS AppleDouble `._*` files).
- **Acquired Version & Licence:** `zenodo-17513247`, **CC-BY-4.0**.
- **Cohort:** **`70`** unique Czech children aged **9–10 years** (`35` `dyslexic` = `1`, `35` `non-dyslexic` = `0`, zero exclusions).
- **Reading Tasks (`250 Hz` binocular recording):**
  1. `T1_Syllables` (`33` features, `90` subline AOIs)
  2. `T4_Meaningful_Text` (`33` features, `100` subline AOIs)
  3. `T5_Pseudo_Text` (`33` features, `102` subline AOIs)
- **Feature Sets Evaluated:**
  - **Prespecified Primary (`E4_combined_3task`):** `99` predictive features (`33 × 3` tasks; `0` missing values, `0` forbidden columns).
  - **Secondary Comparative:** `E1_T1_Syllables` (`33`), `E2_T4_Meaningful_Text` (`33`), `E3_T5_Pseudo_Text` (`33`), `E5_combined_with_contrasts` (`103` = `99` + `4` cross-task contrasts).
  - **Isolated Confounds:** `12` QC/pupil features (`*_qc_zero_gaze_both_pct`, `*_qc_valid_pupil_pct`, `*_pupil_left_valid_mean`, `*_pupil_right_valid_mean`) stored separately in `etdd70_qc_pupil_separate.parquet` and excluded from all primary models.

---

## B. Experimental Methodology
- **Cross-Validation Design:** `5`-fold outer × `3`-fold inner participant-grouped `StratifiedGroupKFold` (`random_seed=42`, `56` training / `14` test participants per outer fold; `split_manifest.json` reused identically across Prompts 7A, 8A, and 8B).
- **Model Families:** `DummyClassifier` (stratified), `LogisticRegression` (L1/L2), `SVC` (linear/RBF, Platt-scaled `predict_proba`), `RandomForestClassifier`, `XGBClassifier`, `LGBMClassifier`.
- **Fold-Local Preprocessing:** `SimpleImputer(median)` → `VarianceThreshold(0.0)` (removes the `3` constant `*_n_between_line_regress_trial` columns inside training folds) → `CorrelationThresholdFilter(threshold in {None, 0.98})` → `StandardScaler()` (for `LogisticRegression` and `SVM` only).
- **Nested Model Selection & OOF Evaluation:** Within each outer training fold, inner `3`-fold CV optimised `balanced_accuracy` across all `5` non-dummy families (`24` configs/model). The winning pipeline per fold predicted once on the untouched `14`-subject outer test fold, generating `70` unique pooled out-of-fold (OOF) predictions.

---

## C. Primary Result (`E4_combined_3task` Nested Model Selection)
From `outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/experiment_results.csv`:
- **Outer-Fold Mean ± SD (`5` folds):**
  - **Balanced Accuracy:** **`0.8345 ± 0.1517`**
  - **Accuracy:** **`0.8286`**
  - **F1-Score:** **`0.8135`**
  - **ROC-AUC:** **`0.9050`**
  - **PR-AUC (Average Precision):** **`0.9342`**
  - **MCC:** **`0.6760`**
  - **Sensitivity / Specificity:** `0.7643 / 0.9048`
- **Pooled Out-of-Fold (`N=70`):**
  - **Pooled OOF Balanced Accuracy:** **`0.8286`** (`95%` bootstrap CI: `0.7429–0.9143`)
  - **Pooled OOF ROC-AUC:** `0.8759` (`95%` CI: `0.7886–0.9510`) | **Pooled PR-AUC:** `0.9083` (`95%` CI: `0.8479–0.9631`)
  - **Pooled OOF Confusion Matrix:** `TN=32, FP=3, FN=9, TP=26` | **Brier Score:** `0.1407`
- **Selected Families Across Folds:** Folds `0–3` selected `LogisticRegression` (`0.9286`, `0.7857`, `0.8542`, `1.0000` outer balanced accuracy); Fold `4` selected `RandomForest` (`0.6042` outer balanced accuracy).

---

## D. Secondary and Exploratory Results

1. **Fixed-Family Models on `E4` (`99` features, Secondary):**
   - `LogisticRegression`: `0.8762 ± 0.0877` Bal. Acc, `0.9384 ± 0.0806` fold-mean ROC-AUC; Pooled OOF (`N=70`): `0.8714` Bal. Acc (`95%` CI `0.8000–0.9429`), `0.9184` ROC-AUC (`95%` CI `0.8424–0.9780`), Brier `0.1184`, CM `33/2/7/28`, `train − outer` gap `+0.0488`.
   - `SVM`: `0.8234 ± 0.1148` Bal. Acc (`0.8865` pooled ROC-AUC).
   - `XGBoost` / `LightGBM` / `Random Forest`: `0.7948` / `0.7694` / `0.7538` Bal. Acc (with substantial `train − outer` overfitting gaps `+0.1623` to `+0.1967`).
   - `DummyClassifier` (stratified): `0.5206 ± 0.0393` Bal. Acc (`0.5286` pooled Bal. Acc & ROC-AUC).
2. **Simple Interpretable Baselines (Prompt 8B Exp A):**
   - `A1_t4_core_4` (`4` `T4` features, untuned `LR C=1`): `0.8581 ± 0.0854` Bal. Acc (`0.9216` pooled ROC-AUC).
   - `A3_3task_classic_24` (`8` core features × `3` tasks, tuned `LR`): `0.8794 ± 0.0904` Bal. Acc (`0.8714` pooled Bal. Acc, `0.9192` pooled ROC-AUC).
3. **Task Ablation (Prompt 8B Exp B, Exploratory `7`-Way):**
   - `T4_Meaningful_Text` was the primary contributor (`T4` `0.8470`, `T1+T4` `0.8544`, `T4+T5` `0.8526`, `T1+T4+T5` `0.8345` nested selection vs. `T1` `0.7990`, `T5` `0.8101`, `T1+T5` `0.7972`).
4. **Feature Reduction (Prompt 8B Exp C, Fold-Local):**
   - `5–15` in-fold selected features (`f_classif k=5` `LR`: `0.8619 ± 0.0828`; `l1_logreg k=15` `LR`: `0.8637 ± 0.1346`, Brier `0.1065`) matched `99`-feature `E4` (`p_mcnemar=1.000`). Exploratory peak `l1_logreg k=10` + `SVM` (`0.9196 ± 0.0911`) had low stability (`Jaccard=0.3516`).
5. **Robustness & Calibration (Prompt 8B Exp D):**
   - Removing scaling dropped `E4` `LR` by `9.4` points (`0.8476 → 0.7540`); `StandardScaler` and `MinMaxScaler` outperformed `RobustScaler`. Uncalibrated `E4` `LR` achieved the lowest Brier score (`0.1184`); extra in-fold `CalibratedClassifierCV` on `N=56` folds worsened Brier (`0.1340–0.1358`).
6. **SHAP & Feature Stability (Prompt 8A Exps A–B):**
   - `T4_Meaningful_Text` held the largest mean normalized `|SHAP|` share (`0.3808` nested selection, `0.3889` fixed `LR`).
   - Top consistent predictors (`T4_reading_speed_aoi_per_sec`, `T4_backward_sacc_prop`, `T1_reading_speed_aoi_per_sec`, `T4_ratio_progress_regress`, `T4_subline_mean_revisits`) showed moderate cross-fold stability (`Spearman ρ = 0.4318` fixed `LR`, `0.3572` nested) and positive agreement with held-out balanced-accuracy permutation drops (`ρ = 0.6788` / `0.5044`).
7. **Label Permutation Pilot (Prompt 8A Exp C):**
   - `20 / 20` valid permutations (`0` failed) refitting the full `5×3` nested model-selection pipeline: null mean `0.4830 ± 0.0599` (max `0.6093`), `0 / 20` ≥ observed `0.8345`, pilot empirical `p = 0.0476` (preliminary pilot evidence only; no confirmatory significance claim).

---

## E. Statistical Findings (`N=70` Pooled OOF, Prompt 8B)
- **Versus Chance (`DummyClassifier`):** Both `E4` nested selection (`p_mcnemar_exact=0.0005`, **`p_holm=0.0081`**, paired Brier permutation `p_holm=0.0034`) and `E4` `LogisticRegression` (`p_mcnemar_exact=0.0001`, **`p_holm=0.0012`**, Brier `p_holm=0.0034`) significantly outperform chance.
- **Between Active Models / Tasks / Reductions:** Across `17` paired tests after Holm–Bonferroni correction, **no** active model, task subset, contrast set (`E5`), simple baseline, or reduced feature set showed statistically significant superiority over `E4_logreg` or `E4_nested_selection` (`all p_holm >= 0.0510`).

---

## F. Limitations & Scientific Disclaimers
- **Small Sample Size (`N=70`; `14` test participants/fold):** Wide `95%` confidence intervals (`15–20` percentage points) and high fold-to-fold variance (`±0.08–0.15` SD).
- **No External Validation:** All findings derive from internal `5×3` CV on a single `70`-child Czech cohort; generalisation to other languages, ages, or clinical settings is untested.
- **Moderate Feature Stability & Collinear Predictors:** `7` training-fold collinear clusters (`|r| >= 0.90`, up to `27` features) prevent interpreting individual features as independent drivers.
- **Preliminary Label-Permutation Pilot:** `N=20` permutations (`p=0.0476`) cannot support formal permutation significance (`1,000` permutations infeasible serially on local hardware).
- **No Clinical Validity or Causal Claims:** Models are research screening prototypes, not clinically validated diagnostic tools; SHAP and permutation importance measure statistical predictive attribution, not causal neuro-ocular mechanisms.
