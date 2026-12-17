# ETDD70 Feature Extraction Report (Stage 6A)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Track:** Track A (Complementary Behavioural Eye-Tracking) | **Execution Date:** 2026-12-18

---

## 1. Execution Summary

- **Participants Processed:** **`70 / 70`** unique participants (`0` excluded), `1` row per participant.
- **Class Distribution:** **`35` `dyslexic` (`mapped_label=1`)**, **`35` `non-dyslexic` (`mapped_label=0`)**.
- **Execution Time:** **`43.388` seconds** | **Peak Traced Memory:** **`1096.02` MB**
- **Output Storage Consumed:** **`513.71` KB** (`486.53 KB` feature/label tables + `27.18 KB` QC/provenance reports)
- **Remaining Free Disk Space:** **`57.59 GB`** / `475.65 GB`

---

## 2. Extracted Feature Sets & Dimensions

| Artifact (`data/processed/etdd70/features/`) | Dimensions | Feature-to-Participant Ratio | Notes |
| :--- | :--- | :--- | :--- |
| `etdd70_labels.parquet` / `.csv` | `70 × 3` | — | Separate `subject_id`, `original_label`, `mapped_label` |
| `etdd70_features_T1_Syllables.parquet` | `70 × 34` (`33` features) | `0.471` | `9` fixation, `10` saccade, `14` reading/AOI (`90` subline AOIs) |
| `etdd70_features_T4_Meaningful_Text.parquet` | `70 × 34` (`33` features) | `0.471` | `9` fixation, `10` saccade, `14` reading/AOI (`100` subline AOIs) |
| `etdd70_features_T5_Pseudo_Text.parquet` | `70 × 34` (`33` features) | `0.471` | `9` fixation, `10` saccade, `14` reading/AOI (`102` subline AOIs) |
| `etdd70_features_combined_3task.parquet` | `70 × 100` (`99` features) | `1.414` | Combined 3-task features (`33 × 3`) |
| `etdd70_features_combined_with_contrasts.parquet` / `.csv` | `70 × 104` (`103` features) | `1.471` | `99` 3-task + `4` normalized cross-task contrasts |
| `etdd70_qc_pupil_separate.parquet` | `70 × 13` (`12` features) | `0.171` | Separate QC zero-gaze % & valid (`>0`) pupil stats (`4 × 3`) |

---

## 3. Quality Control, Constant Columns, Collinearity & Cross-Checks

- **Missing, Infinite & Non-Numeric Values:** **`0` missing values**, **`0` infinities**, **`0` non-numeric predictive columns**.
- **Constant Columns Observed (`3`):** `T1_n_between_line_regress_trial`, `T4_n_between_line_regress_trial`, `T5_n_between_line_regress_trial` (all `0` across all 70 subjects in author `*_metrics.csv`). Retained cleanly here and flagged for **in-fold** zero-variance filtering in Prompt 7A.
- **Redundant Collinear Pairs (`|r| >= 0.98`):** `26` pairs observed (e.g., `n_sacc_trial` vs `n_fix_trial` `|r| = 1.0`; `dwell_time_trial_ms` vs `sum_fix_dur_ms` `|r| >= 0.9989`; `subline_mean_dwell_ms` vs `line_mean_dwell_ms` `|r| >= 0.9998`). Documented for Stage C ablation and in-fold regularisation/selection.
- **Manual Source Cross-Checks:** Independently verified `T1_median_fix_dur_ms`, `T1_backward_sacc_prop`, `T1_subline_mean_dwell_ms`, `T1_reading_speed_aoi_per_sec`, and `T1_qc_zero_gaze_both_pct` for participants `1003` and `1009` against raw/cleaned Parquet sources with exact agreement to 4 decimal places.
- **Model Training Status:** **No models trained**, no performance metrics computed, ready for Prompt 7A (`configs/experiments/etdd70_prompt7a_template.yaml`).
