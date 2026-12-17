# ETDD70 Feature Dictionary

**Total Documented Variables:** `115` (`99` 3-task primary + `4` task contrasts + `12` separate QC/pupil).  
**Full Machine-Readable Dictionary:** `outputs/features/etdd70/feature_dictionary.csv`

---

## 1. Per-Task Primary Predictive Features (`33` per task; prefixes `T1_`, `T4_`, `T5_`)

### Category A: Fixation Features (`9` per task)
| Suffix | Unit | Calculation Method |
| :--- | :--- | :--- |
| `n_fix_trial` | count | Author-supplied total fixation count in trial (`*_metrics.csv`) |
| `sum_fix_dur_ms` | ms | Author-supplied sum of fixation durations (`sum_fix_dur_trial`) |
| `mean_fix_dur_ms` | ms | Author-supplied mean fixation duration (`mean_fix_dur_trial`) |
| `median_fix_dur_ms` | ms | Median `duration_ms` across `fixations_cleaned.parquet` |
| `std_fix_dur_ms` | ms | Sample SD (`ddof=1`) of fixation `duration_ms` |
| `q90_fix_dur_ms` | ms | 90th percentile of fixation `duration_ms` |
| `fix_rate_hz` | fixations/s | `n_fix_trial / ((time.max() - time.min()) / 1e6)` (raw timestamps in $\mu$s) |
| `mean_fix_disp_x` | spatial unit | Mean horizontal fixation dispersion (`disp_x`) |
| `mean_fix_disp_y` | spatial unit | Mean vertical fixation dispersion (`disp_y`) |

### Category B: Saccade Features (`10` per task)
| Suffix | Unit | Calculation Method |
| :--- | :--- | :--- |
| `n_sacc_trial` | count | Author-supplied total saccade count in trial |
| `mean_sacc_dur_ms` | ms | Author-supplied `mean_sacc_dur_trial` |
| `median_sacc_dur_ms` | ms | Median `duration_ms` across `saccades_cleaned.parquet` |
| `mean_sacc_ampl_px` | px | Author-supplied `mean_sacc_ampl_trial` |
| `median_sacc_ampl_px` | px | Median `ampl` across `saccades_cleaned.parquet` |
| `std_sacc_ampl_px` | px | Sample SD (`ddof=1`) of saccade `ampl` |
| `mean_sacc_avg_vel` | px/s | Mean `avg_vel` across saccades |
| `mean_sacc_peak_vel` | px/s | Mean `peak_vel` across saccades |
| `backward_sacc_prop` | proportion `[0, 1]` | Mean of `(end_x - start_x) < 0` (`ampl_x` in source is unsigned, so `end_x - start_x` is used) |
| `ratio_progress_regress` | ratio | Author-supplied `ratio_progress_regress_trial` |

### Category C: Reading & AOI Features (`14` per task; `subline` and `line` AOIs separated to prevent double-counting)
| Suffix | Unit | Calculation Method |
| :--- | :--- | :--- |
| `dwell_time_trial_ms` | ms | Author-supplied `dwell_time_trial` |
| `n_regress_trial` | count | Author-supplied `n_regress_trial` |
| `n_within_line_regress_trial` | count | Author-supplied `n_within_line_regress_trial` |
| `n_between_line_regress_trial` | count | Author-supplied `n_between_line_regress_trial` *(observed constant `0` in ETDD70)* |
| `subline_mean_dwell_ms` | ms | Mean `dwell_time_aoi` over `aoi_kind == 'subline'` (`90`/`100`/`102` AOIs) |
| `subline_mean_first_fix_dur_ms` | ms | Mean `first_fix_dur_aoi` over visited `subline` AOIs |
| `subline_mean_first_visit_dwell_ms` | ms | Mean `dwell_time_first_visit_aoi` over `subline` AOIs |
| `subline_mean_rereading_dwell_ms` | ms | Mean `dwell_time_rereading_aoi` over `subline` AOIs |
| `subline_mean_revisits` | count/AOI | Mean `n_revisits_aoi` over `subline` AOIs |
| `subline_skipped_prop` | proportion `[0, 1]` | Mean `skipped_aoi` across `subline` AOIs |
| `line_mean_dwell_ms` | ms | Mean `dwell_time_aoi` over `aoi_kind == 'line'` (`10`/`7`/`7` AOIs) |
| `line_mean_rereading_dwell_ms` | ms | Mean `dwell_time_rereading_aoi` over `line` AOIs |
| `line_mean_revisits` | count/line | Mean `n_revisits_aoi` over `line` AOIs |
| `reading_speed_aoi_per_sec` | AOIs/s | `n_subline_aois / (dwell_time_trial_ms / 1000)` (stimulus-length normalized) |

---

## 2. Optional Cross-Task Normalized Contrasts (`4` features) & Separate QC/Pupil (`12` features)

- **Normalized Task Contrasts:** `contrast_T5_vs_T4_mean_fix_dur_ratio`, `contrast_T5_vs_T4_reading_speed_ratio`, `contrast_T5_vs_T4_backward_sacc_diff`, `contrast_T1_vs_T4_mean_fix_dur_ratio`.
- **Separate QC & Pupil Table (`etdd70_qc_pupil_separate.parquet`):** `{T}_qc_zero_gaze_both_pct`, `{T}_qc_valid_pupil_pct`, `{T}_pupil_left_valid_mean` (computed strictly on `pupil_left > 0`), `{T}_pupil_right_valid_mean` (`pupil_right > 0`). Kept separate to prevent lighting/blink confounding in primary models.
