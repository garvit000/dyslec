# ETDD70 SHAP Explainability Report (Experiment A — Prompt 8A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Track:** Track A (Complementary Behavioural Eye-Tracking; `ds003126` neuroimaging remains primary)  
**Date:** 2026-12-19 | **Primary Reference:** `E4_combined_3task` (`99` features, `N=70`, `5×3` Nested CV, Seed `42`)

---

## 1. Methodology & Feature-Name Verification

- **Fold-Specific Isolation:** Using the saved outer-fold pipelines from Prompt 7A (`outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/pipelines/E4_combined_3task/`), each outer test fold (`14` participants) was explained strictly by the model fitted on the corresponding `56`-participant outer training fold.
- **Verified Feature Mapping:** `get_retained_feature_names` traced `VarianceThreshold(0.0)` and `CorrelationThresholdFilter` (`0.98` when selected) per fold, verifying exact matrix width alignment (`80` or `96` retained features depending on fold) before mapping SHAP columns back to the `99` original `E4` feature names (features pruned in-fold receive `0.0` SHAP contribution).
- **Appropriate Explainers:**
  - `LogisticRegression` (Primary Nested Selection Folds 0–3; Fixed `E4` `LogisticRegression` Folds 0–4): `shap.LinearExplainer(clf, X_tr_trans)` using outer training fold `X_tr_trans` as background (log-odds scale).
  - `RandomForestClassifier` (Primary Nested Selection Fold 4): `shap.TreeExplainer(clf)` extracting positive-class (`dyslexic=1`) SHAP values (`shape = (14, 96)` on probability-margin scale).
  - Because `LinearExplainer` and `TreeExplainer` differ in raw output units (log-odds vs. probability margin), cross-fold aggregations in the mixed-family primary track use **fold-normalized `|SHAP|` shares** (summing to `1.0` per fold), while the homogeneous `E4` `LogisticRegression` track additionally provides a unified log-odds OOF beeswarm across all `70` participants.

---

## 2. Task-Level Contribution Analysis (`T1` vs. `T4` vs. `T5`)

Source: `outputs/experiments/etdd70_prompt8a/shap_task_shares.csv`.

| Track | `T1_Syllables` Share (Mean ± SD) | `T4_Meaningful_Text` Share (Mean ± SD) | `T5_Pseudo_Text` Share (Mean ± SD) |
| :--- | :---: | :---: | :---: |
| **`E4` Nested Model Selection (Primary)** | `0.3667 ± 0.1392` | **`0.3808 ± 0.1613`** | `0.2525 ± 0.0972` |
| **`E4` Fixed `LogisticRegression`** | `0.3226 ± 0.0485` | **`0.3889 ± 0.1501`** | `0.2886 ± 0.1055` |

- **Are meaningful-text (`T4`) features consistently influential?** **Yes.** `T4_Meaningful_Text` holds the largest mean SHAP share in both tracks (`38.1%` primary nested, `38.9%` fixed `LogisticRegression`), peaking at `62.83%` in Fold 3 (`1.0000` outer balanced accuracy). Notably, the single exception is Fold 4 of nested selection (`RandomForestClassifier`), which allocated `60.93%` of SHAP mass to collinear `T1` duration features (`T1_dwell_time_trial_ms`, `T1_line_mean_dwell_ms`, `T1_subline_mean_dwell_ms`) and only `19.19%` to `T4`, coinciding with Fold 4's drop to `0.6042` balanced accuracy.

---

## 3. Global & Fold-Level Top Features (Held-Out OOF)

Sources: `outputs/experiments/etdd70_prompt8a/feature_importance_summary.csv`, `plots/shap_summary_e4.png`, `plots/shap_beeswarm_e4_logreg.png`.

| Rank | Feature (`E4` Nested Selection) | Task | Mean Norm. `|SHAP|` ± SD | Top-15 Freq (`/5`) | `E4` Fixed LogReg Mean Norm. `|SHAP|` | Predictive Direction (`E4` LogReg Beeswarm) |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| `1` | `T4_reading_speed_aoi_per_sec` | `T4` | `0.0730 ± 0.1119` | `4/5` | `0.1106` | Lower speed → higher predicted dyslexia log-odds |
| `2` | `T4_backward_sacc_prop` | `T4` | `0.0583 ± 0.0579` | `4/5` | `0.0573` | Higher backward proportion → higher dyslexia log-odds |
| `3` | `T1_reading_speed_aoi_per_sec` | `T1` | `0.0542 ± 0.0598` | `5/5` | `0.1249` | Lower speed → higher predicted dyslexia log-odds |
| `4` | `T1_dwell_time_trial_ms` | `T1` | `0.0416 ± 0.0871` | `1/5` | `0.0020` | Driven by Fold 4 `RandomForest` (`0.197` in Fold 4) |
| `5` | `T4_subline_mean_revisits` | `T4` | `0.0384 ± 0.0350` | `3/5` | `0.0353` | More AOI revisits → higher dyslexia log-odds |
| `6` | `T5_median_fix_dur_ms` | `T5` | `0.0383 ± 0.0387` | `4/5` | `0.0379` | Longer median fixation → higher dyslexia log-odds |
| `7` | `T4_ratio_progress_regress` | `T4` | `0.0278 ± 0.0232` | `4/5` | `0.0278` | Higher prog/reg ratio → lower dyslexia log-odds |
| `8` | `T1_line_mean_dwell_ms` | `T1` | `0.0250 ± 0.0505` | `1/5` | `0.0020` | Driven by Fold 4 `RandomForest` |
| `9` | `T4_median_sacc_dur_ms` | `T4` | `0.0230 ± 0.0232` | `3/5` | `0.0220` | Longer saccade dur → higher dyslexia log-odds |
| `10` | `T4_n_regress_trial` | `T4` | `0.0198 ± 0.0193` | `3/5` | `0.0233` | More regressions → higher dyslexia log-odds |

---

## 4. Participant-Level Explanations & Interpretive Guardrails

Illustrative held-out explanations from `shap_participant_explanations.csv` (primary nested selection):
- **Participant `1003` (Fold 0, True `0` → Pred `0`, `p=0.154`, `LogisticRegression`):** Driven toward non-dyslexic by `T4_ratio_progress_regress=-0.1468`, `T4_n_regress_trial=-0.1330`, `T4_n_within_line_regress_trial=-0.1330`.
- **Participant `1113` (Fold 0, True `1` → Pred `1`, `p=0.732`, `LogisticRegression`):** Driven by `T4_median_sacc_dur_ms=-0.1954` offset by `T5_median_fix_dur_ms=+0.1306` and multiple smaller positive speed/regression terms.
- **Participant `1021` (Fold 4, True `1` → Pred `0`, `p=0.147`, `RandomForest` FN):** Misclassified when Fold 4 `RF` assigned `-0.1032`, `-0.0549`, and `-0.0399` across three collinear `T1` dwell-time measures (`T1_dwell_time_trial_ms`, `T1_line_mean_dwell_ms`, `T1_subline_mean_dwell_ms`).

**Strict Scientific Distinction:** SHAP values quantify **predictive feature contributions inside a fitted statistical model**, **not** causal eye-movement mechanisms or clinical diagnostic biomarkers. Because eye-tracking features form dense collinear clusters, attribution can split or shift across correlated variables without reflecting independent causal effects.
