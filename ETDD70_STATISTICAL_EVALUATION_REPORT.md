# ETDD70 Statistical Evaluation Report (Prompt 8B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-18 | **Random Seed:** `42` | **Bootstrap Resamples:** `2,000` | **Paired Permutations:** `5,000`

---

## 1. Research Question
What are the participant-level uncertainty intervals (`95%` confidence intervals) around `ETDD70` out-of-fold metrics, and which observed differences between the primary `E4` pipelines, chance baseline, simple interpretable baselines, task subsets, and reduced feature sets are statistically distinguishable at `N=70` after multiple-comparison correction?

## 2. Dataset and Participant Details
`70` unique `ETDD70` participants (`35` dyslexic = `1`, `35` non-dyslexic = `0`) with complete, aligned pooled out-of-fold predictions (`N=70` per model).

## 3. Experimental Methodology
1. **Stratified Participant Bootstrap (`B=2,000`, `seed=42`):** Resampled `35` dyslexic and `35` non-dyslexic participants with replacement on pooled OOF predictions (`N=70`) to obtain `95%` percentile CIs for balanced accuracy, ROC-AUC, PR-AUC, F1, and Brier score.
2. **Exact Paired Comparisons (`N=70`):**
   - **Exact McNemar test** (`scipy.stats.binomtest` on discordant participant pairs) for binary prediction correctness.
   - **Paired sign-flip permutation test (`B=5,000`)** on participant-level Brier loss differences (`Brier_B − Brier_A`).
3. **Multiple-Comparison Adjustment:** **Holm–Bonferroni** step-down correction (`p_mcnemar_holm`, `p_perm_brier_holm`) across all `17` paired tests.

## 4. Exact Feature Sets
Evaluated on identical `N=70` participant cohorts across Prompt 7A (`E4` nested selection, `E4` fixed families, `E1`, `E2`, `E3`, `E5`) and Prompt 8B (`A1`, `A2`, `A3`, `C_l1_k10`, `C_l1_k15`, `C_fclassif_k15`).

## 5. Cross-Validation Design
All OOF predictions originate from the exact same `5`-fold outer `StratifiedGroupKFold` partition (`split_manifest.json`). Note explicitly: the `5` outer folds share overlapping training folds and are **not** five independent datasets; inference is therefore conducted at the pooled `N=70` participant level rather than treating `n=5` fold scores as independent trials.

## 6. Results
Sources: `outputs/experiments/etdd70_prompt8b/stat_bootstrap_cis.csv` and `stat_paired_comparisons.csv`.

### 6.1 Participant-Level Bootstrap 95% Confidence Intervals (Pooled OOF, `N=70`)

| Identifier | Role | Bal. Acc (95% CI) | ROC-AUC (95% CI) | PR-AUC (95% CI) | F1 (95% CI) | Brier Score (95% CI) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`E4_nested_selection`** | **Primary** | `0.8286 (0.7429–0.9143)` | `0.8759 (0.7886–0.9510)` | `0.9083 (0.8479–0.9631)` | `0.8125 (0.7000–0.9091)` | `0.1407 (0.0906–0.1928)` |
| `E4_dummy` | Chance Ref. | `0.5286 (0.4143–0.6429)` | `0.5286 (0.4143–0.6429)` | `0.5151 (0.4636–0.5952)` | `0.5217 (0.3823–0.6486)` | `0.4714 (0.3571–0.5857)` |
| `E4_logreg` | Secondary Fixed | `0.8714 (0.8000–0.9429)` | `0.9184 (0.8424–0.9780)` | `0.9356 (0.8790–0.9807)` | `0.8615 (0.7666–0.9412)` | `0.1184 (0.0801–0.1627)` |
| `E4_svm` | Secondary Fixed | `0.8143 (0.7286–0.9000)` | `0.8865 (0.7918–0.9625)` | `0.9192 (0.8573–0.9710)` | `0.8000 (0.6885–0.8955)` | `0.1284 (0.0825–0.1800)` |
| `E4_xgb` | Secondary Fixed | `0.7857 (0.6857–0.8857)` | `0.8555 (0.7563–0.9396)` | `0.8729 (0.7871–0.9490)` | `0.7826 (0.6667–0.8824)` | `0.1502 (0.0991–0.2053)` |
| `E4_lgbm` | Secondary Fixed | `0.7571 (0.6571–0.8571)` | `0.8314 (0.7285–0.9167)` | `0.8589 (0.7750–0.9304)` | `0.7536 (0.6349–0.8493)` | `0.1654 (0.1172–0.2210)` |
| `E4_rf` | Secondary Fixed | `0.7429 (0.6286–0.8429)` | `0.8539 (0.7494–0.9363)` | `0.8677 (0.7632–0.9512)` | `0.7353 (0.6086–0.8406)` | `0.1545 (0.1005–0.2167)` |
| `A1_t4_core_4_tuned` | Baseline | `0.8143 (0.7143–0.9000)` | `0.8767 (0.7902–0.9494)` | `0.8778 (0.7918–0.9540)` | `0.8169 (0.7222–0.9014)` | `0.1479 (0.1076–0.1916)` |
| `A3_3task_classic_24_tuned` | Baseline | `0.8714 (0.7996–0.9429)` | `0.9192 (0.8465–0.9771)` | `0.9422 (0.8938–0.9820)` | `0.8657 (0.7761–0.9412)` | `0.1123 (0.0712–0.1592)` |
| `C_l1_k15_logreg` | Exploratory Red. | `0.8571 (0.7714–0.9286)` | `0.9363 (0.8677–0.9853)` | `0.9509 (0.9055–0.9862)` | `0.8485 (0.7541–0.9276)` | `0.1065 (0.0747–0.1432)` |
| `E5_logreg` | Exploratory | `0.8857 (0.8143–0.9571)` | `0.9396 (0.8686–0.9886)` | `0.9540 (0.9085–0.9897)` | `0.8750 (0.7742–0.9552)` | `0.1092 (0.0775–0.1444)` |

### 6.2 Paired OOF Hypothesis Tests (Holm–Bonferroni Adjusted Across `17` Tests)

| Comparison (`A` vs `B`) | Bal. Acc Diff (`A−B`) | ROC-AUC Diff (`A−B`) | Discordant (`A only / B only`) | McNemar `p` (Exact / Holm) | Brier Perm. `p` (Raw / Holm) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `E4_nested_selection` vs `E4_dummy` | `+0.3000` | `+0.3473` | `28 / 7` | **`0.0005 / 0.0081`** | **`0.0002 / 0.0034`** |
| `E4_logreg` vs `E4_dummy` | `+0.3429` | `+0.3898` | `30 / 6` | **`0.0001 / 0.0012`** | **`0.0002 / 0.0034`** |
| `E4_logreg` vs `E4_rf` | `+0.1286` | `+0.0645` | `9 / 0` | `0.0039 / 0.0586` | `0.0554 / 0.6647` |
| `E4_logreg` vs `E4_lgbm` | `+0.1143` | `+0.0869` | `8 / 0` | `0.0078 / 0.1094` | `0.0130 / 0.1820` |
| `E4_logreg` vs `E4_xgb` | `+0.0857` | `+0.0629` | `7 / 1` | `0.0703 / 0.9141` | `0.0758 / 0.7578` |
| `E4_logreg` vs `E4_nested_selection` | `+0.0429` | `+0.0424` | `3 / 0` | `0.2500 / 1.0000` | `0.1276 / 1.0000` |
| `E4_logreg` vs `A1_t4_core_4_tuned` | `+0.0571` | `+0.0416` | `6 / 2` | `0.2891 / 1.0000` | `0.1230 / 1.0000` |
| `E4_logreg` vs `A2_t4_classic_8_tuned` | `+0.0714` | `+0.0171` | `7 / 2` | `0.1797 / 1.0000` | `0.0034 / 0.0510` |
| `E4_logreg` vs `A3_3task_classic_24_tuned` | `0.0000` | `-0.0008` | `1 / 1` | `1.0000 / 1.0000` | `0.7129 / 1.0000` |
| `E4_logreg` vs `E1_T1_logreg` | `+0.1000` | `+0.0800` | `10 / 3` | `0.0923 / 1.0000` | `0.0630 / 0.6929` |
| `E4_logreg` vs `E2_T4_logreg` | `+0.0571` | `-0.0016` | `7 / 3` | `0.3438 / 1.0000` | `0.9994 / 1.0000` |
| `E5_logreg` vs `E4_logreg` | `+0.0143` | `+0.0212` | `1 / 0` | `1.0000 / 1.0000` | `0.2611 / 1.0000` |
| `E4_logreg` vs `C_l1_k15_logreg` | `+0.0143` | `-0.0180` | `2 / 1` | `1.0000 / 1.0000` | `0.1624 / 1.0000` |

## 7. Statistical Limitations
With `N=70`, `95%` balanced-accuracy confidence intervals span `~14–21` percentage points (`E4_nested_selection`: `0.7429–0.9143`). Statistical power is sufficient only for large effects (`vs dummy`, `p_holm < 0.01`), not for `2–10` percentage-point differences between competing models or task subsets. Furthermore, pooled OOF predictions come from models fitted on overlapping `56`-subject training folds, so bootstrap CIs reflect conditional OOF variability rather than infinite-population variance.

## 8. Interpretation
1. `E4_nested_selection` (`p_mcnemar_holm=0.0081`) and `E4_logreg` (`p_mcnemar_holm=0.0012`) reliably outperform chance.
2. No model family, task subset, contrast addition (`E5`), or feature-reduction configuration achieved statistically significant superiority over `E4_logreg` or `E4_nested_selection` after Holm–Bonferroni correction (`all p_holm >= 0.0510`).
3. Unadjusted McNemar comparisons (`p=0.0039` vs `RF`, `p=0.0078` vs `LGBM`) suggest `LogisticRegression` generalizes more reliably than tree ensembles on `N=70 / p=99`, though this remains borderline after multiplicity adjustment (`p_holm=0.0586` and `0.1094`).

## 9. Reproducibility Information
- **Code:** `src/dyslec/experiments/prompt8b/stats_and_plots.py`
- **Outputs:** `outputs/experiments/etdd70_prompt8b/stat_{bootstrap_cis,paired_comparisons}.csv`
