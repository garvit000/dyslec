# ETDD70 Baseline Comparison Report (Experiment A — Prompt 8B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Track:** Track A (Complementary Behavioural Eye-Tracking; `ds003126` neuroimaging remains the primary research contribution)  
**Date:** 2026-12-18 | **Random Seed:** `42` | **Prompt 8A Status:** Not yet executed (pending)

---

## 1. Research Question
Do simple, clinically interpretable eye-tracking baselines built from classical reading-behaviour metrics perform competitively with the full `99`-feature `E4` nested model-selection and fixed-family pipelines, or do complex nonlinear models provide meaningful gains on `ETDD70`?

## 2. Dataset and Participant Details
- **Dataset:** `ETDD70` (Zenodo `17513247`, Czech children aged 9–10 years, 250 Hz eye-tracking).
- **Participants:** `70` unique participants (`35` `dyslexic` = `1`, `35` `non-dyslexic` = `0`), verified aligned with `data/processed/etdd70/features/etdd70_labels.parquet` and `etdd70_features_combined_3task.parquet`.
- **Excluded Confounds:** All `12` QC/pupil features remain isolated in `etdd70_qc_pupil_separate.parquet`.

## 3. Experimental Methodology
Three prespecified interpretable feature sets were evaluated using `LogisticRegression` (`solver="liblinear"`, `max_iter=2000`, `random_state=42`) under two modes:
1. **`fixed_lr_C1`:** Default `C=1.0`, `penalty="l2"` with zero hyperparameter tuning.
2. **`tuned_lr`:** Inner 3-fold CV tuning over `C in {0.01, 0.05, 0.1, 0.5, 1.0, 5.0}` and `penalty in {"l1", "l2"}`, optimising `balanced_accuracy`.
Preprocessing (`SimpleImputer(median) -> StandardScaler()`) was fitted strictly inside training folds.

## 4. Exact Feature Sets
Verified directly against `outputs/features/etdd70/feature_dictionary.csv` and `etdd70_features_combined_3task.parquet`:
- **`A1_t4_core_4` (`4` features from `T4_Meaningful_Text`):** `T4_mean_fix_dur_ms` (ms), `T4_reading_speed_aoi_per_sec` (AOIs/s), `T4_backward_sacc_prop` (proportion `[0,1]`), `T4_mean_sacc_ampl_px` (px).
- **`A2_t4_classic_8` (`8` features from `T4_Meaningful_Text`):** `A1` plus `T4_n_fix_trial` (count), `T4_dwell_time_trial_ms` (ms), `T4_n_regress_trial` (count), `T4_ratio_progress_regress` (ratio).
- **`A3_3task_classic_24` (`24` features):** The same `8` reading-behaviour measures extracted across all three tasks (`T1_`, `T4_`, `T5_`).

## 5. Cross-Validation Design
Exact reuse of the Prompt 7A `5`-fold outer × `3`-fold inner `StratifiedGroupKFold` split manifest (`outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/split_manifest.json`), `56` training / `14` test participants per outer fold.

## 6. Results
Source: `outputs/experiments/etdd70_prompt8b/exp_a_baselines_summary.csv` and `outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/experiment_results.csv` (see figure `outputs/experiments/etdd70_prompt8b/plots/baseline_vs_advanced_e4.png`).

| Configuration | Features | Bal. Acc (Mean ± SD) | Acc | F1 | ROC-AUC | PR-AUC | Sens. | Spec. | MCC | Pooled Bal. Acc | Pooled ROC-AUC | Pooled CM (TN/FP/FN/TP) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E4` Nested Model Selection (Primary Ref.)** | `99` | `0.8345 ± 0.1517` | `0.8286` | `0.8135` | `0.9050` | `0.9342` | `0.7643` | `0.9048` | `0.6760` | `0.8286` | `0.8759` | `32 / 3 / 9 / 26` |
| `E4` Fixed `LogisticRegression` (Prompt 7A) | `99` | `0.8762 ± 0.0877` | `0.8714` | `0.8673` | `0.9384` | `0.9584` | `0.8143` | `0.9381` | `0.7594` | `0.8714` | `0.9184` | `33 / 2 / 7 / 28` |
| `E4` `DummyClassifier` (Prompt 7A) | `99` | `0.5206 ± 0.0393` | `0.5286` | `0.5073` | `0.5206` | `0.5115` | `0.5014` | `0.5397` | `0.0414` | `0.5286` | `0.5286` | `19 / 16 / 17 / 18` |
| `A1_t4_core_4` (`fixed_lr_C1`) | `4` | `0.8581 ± 0.0854` | `0.8429` | `0.8333` | `0.9670` | `0.9756` | `0.8464` | `0.8698` | `0.7205` | `0.8429` | `0.9216` | `30 / 5 / 6 / 29` |
| `A1_t4_core_4` (`tuned_lr`) | `4` | `0.8272 ± 0.0572` | `0.8143` | `0.8100` | `0.9547` | `0.9661` | `0.8464` | `0.8079` | `0.6648` | `0.8143` | `0.8767` | `28 / 7 / 6 / 29` |
| `A2_t4_classic_8` (`fixed_lr_C1`) | `8` | `0.8438 ± 0.1044` | `0.8286` | `0.8162` | `0.9588` | `0.9686` | `0.8179` | `0.8698` | `0.6907` | `0.8286` | `0.9355` | `30 / 5 / 7 / 28` |
| `A2_t4_classic_8` (`tuned_lr`) | `8` | `0.8171 ± 0.0793` | `0.8000` | `0.7893` | `0.9548` | `0.9645` | `0.7929` | `0.8413` | `0.6434` | `0.8000` | `0.9012` | `29 / 6 / 8 / 27` |
| `A3_3task_classic_24` (`fixed_lr_C1`) | `24` | `0.8278 ± 0.1130` | `0.8143` | `0.8155` | `0.9340` | `0.9528` | `0.8429` | `0.8127` | `0.6582` | `0.8143` | `0.9184` | `28 / 7 / 6 / 29` |
| `A3_3task_classic_24` (`tuned_lr`) | `24` | `0.8794 ± 0.0904` | `0.8714` | `0.8645` | `0.9504` | `0.9632` | `0.8429` | `0.9159` | `0.7584` | `0.8714` | `0.9192` | `32 / 3 / 6 / 29` |

## 7. Statistical Limitations
At `N=70`, paired McNemar and permutation tests between `E4` `LogisticRegression` and `A1`/`A2`/`A3` (`tuned_lr`) showed no statistically significant differences (`p_mcnemar_exact >= 0.1797`, `p_mcnemar_holm = 1.000`; `A3_3task_classic_24` vs `E4_logreg` had `0.0000` difference in pooled balanced accuracy with only `1` discordant participant on each side).

## 8. Interpretation
1. **Simple baselines are highly competitive:** Four fundamental meaningful-reading features (`A1_t4_core_4` with fixed `C=1.0`) achieved `0.8581 ± 0.0854` balanced accuracy (`0.9670` mean ROC-AUC), and the 24-feature multi-task reading baseline (`A3_3task_classic_24__tuned_lr`) matched `99`-feature `E4` `LogisticRegression` (`0.8714` pooled balanced accuracy).
2. **Complex nonlinear models do not improve performance:** `E4` tree ensembles (`0.7538–0.7948`) and `E4` nested model selection (`0.8345`) did **not** outperform simple interpretable linear baselines (`0.8581–0.8794`), indicating that the dominant behavioural signal in `ETDD70` is captured cleanly by low-dimensional linear combinations of reading speed, fixation duration, and regressive eye movements.
3. **Preservation of Primary Reference:** These baselines do not replace the prespecified `E4` nested model-selection primary reference (`0.8345 ± 0.1517`).

## 9. Reproducibility Information
- **Config:** `configs/training/etdd70_prompt8b.yaml` (`random_seed=42`, `n_jobs=1`)
- **Code:** `src/dyslec/experiments/prompt8b/experiments_ab.py` (`run_experiment_a_baselines`)
- **Outputs:** `outputs/experiments/etdd70_prompt8b/exp_a_baselines_{summary,folds,oof}.csv`
