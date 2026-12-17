# ETDD70 Feature Extraction Plan (Track A Readiness)

**Dataset:** `ETDD70` (`12` cleaned Parquet files in `data/processed/etdd70/`, `125.35 MB`)  
**Status:** Ready for Track A execution (not yet executed).

---

## 1. Audit of Processed Parquet Files & QC Conventions

Inspecting all `12` Parquet files (`T1_Syllables`, `T4_Meaningful_Text`, `T5_Pseudo_Text` × `raw`, `fixations`, `saccades`, `metrics`) revealed an essential source-data convention:

- **Zero-Encoded Blinks / Tracking Loss in `raw_cleaned.parquet`:** Stage 5B reported `0.0%` `NaN` missing gaze because `ETDD70` encodes lost tracking/blinks as `0.0` (`gaze_x == 0` & `gaze_y == 0` & `pupil == 0.0`), not `NaN`.
  - Observed `zero_both` rates across tasks: `T1_Syllables` max per-participant `4.61%` (`1.46%`–`1.55%` overall), `T4_Meaningful_Text` max `6.79%`, `T5_Pseudo_Text` max `3.57%`.
  - Minor negative off-screen coordinates exist (`gaze_x_left` down to `-162.15`, `orig_fix_y` 1 row `-36.185`, `saccades` 1–2 rows negative `start_y`/`end_y`).
  - **Code Fix Applied:** Updated `ETDD70Preprocessor._inspect_dataframe` in `src/dyslec/preprocessing/etdd70.py` to report `zero_gaze_both_pct` alongside `missing_gaze_pct`. All `70 / 70` participants remain comfortably eligible (`< 8%` loss).
- **Uniform AOI Structure in `metrics_cleaned.parquet`:** Every subject (`70/70`) has `100` rows in `T1_Syllables` (`90` `subline` + `10` `line`), `107` rows in `T4_Meaningful_Text` (`100` `subline` + `7` `line`), and `109` rows in `T5_Pseudo_Text` (`102` `subline` + `7` `line`); `eye_used == 'b'` (binocular) for all rows.

---

## 2. Available Variables & Planned Feature Groups

1. **Trial-Level Author Metrics (`metrics_cleaned.parquet`, constant per subject-task):** `n_fix_trial`, `sum_fix_dur_trial`, `dwell_time_trial`, `mean_fix_dur_trial`, `n_sacc_trial`, `sum_sacc_dur_trial`, `mean_sacc_dur_trial`, `mean_sacc_ampl_trial`, `ratio_progress_regress_trial`, `n_between_line_regress_trial`, `n_within_line_regress_trial`, `n_regress_trial`, `n_progress_trial`, `n_transit_trial`.
2. **AOI-Aggregated Author Metrics (`aoi_kind == 'subline'` word/syllable level & `'line'` level):** Participant-task summary statistics (mean, SD, median, IQR) of `dwell_time_aoi`, `n_fix_aoi`, `mean_fix_dur_aoi`, `first_fix_dur_aoi`, `first_fix_land_pos_aoi` (note: contains `45`/`598`/`264` `NaN`s and negative values near AOI edges), `dwell_time_first_visit_aoi`, `dwell_time_rereading_aoi`, `n_revisits_aoi`, and `skipped_aoi` proportion.
3. **Fixation Distribution Features (`fixations_cleaned.parquet`):** Distributional stats (mean, SD, median, skewness, 90th percentile) of `duration_ms`, `disp_x`, `disp_y`, and fixation rate (`n_fix / total_task_duration`).
4. **Saccade Kinematics (`saccades_cleaned.parquet`):** Distributional stats of `duration_ms`, `ampl`, `avg_vel`, `peak_vel`, and forward vs. regressive saccade proportion (`ampl_x < 0`).
5. **Task-Specific Opportunities:** Preserve separate per-task feature blocks (`T1_*`, `T4_*`, `T5_*`) plus cross-task lexicality/orthographic contrast ratios (e.g., `T5_Pseudo_Text` vs. `T4_Meaningful_Text` decoding penalty) for Stage C feature-group ablation.

---

## 3. Potential Leakage Variables & Participant Aggregation

- **Forbidden / Identifier Columns (Must Exclude From `X`):** `subject_id`, `sid`, `class_id`, `stimfile` (identical `1` stimulus image per task across all 70 subjects, zero predictive signal, metadata only), `trialid`, `aoi`, `content`, `eye`, `eye_used`, `task`.
- **Participant-Level Aggregation:** Because `metrics_cleaned.parquet` has `100–109` rows per subject per task and `fixations`/`saccades` have `~120–300+` event rows per subject per task, **every feature vector MUST be aggregated to exactly `1` row per participant (`N = 70`)** prior to `StratifiedGroupKFold`, or task-level rows must be grouped strictly by `subject_id` and aggregated at prediction time.
