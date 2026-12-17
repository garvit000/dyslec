# ETDD70 Feature Leakage Audit (Stage 6A)

**Audit Output:** `outputs/features/etdd70/feature_qc_and_leakage_audit.json`  
**Audit Date:** 2026-12-18

---

## 1. Identifier, Metadata & Target-Derived Exclusion Audit

| Variable Inspected | Source Location | Audit Finding | Action Taken |
| :--- | :--- | :--- | :--- |
| `subject_id`, `sid` | All files | Participant identifier (`1003`–`1993`; `int64` in `raw`, `str` in others) | **Excluded** from feature matrices (`forbidden_feature_hits == []`); retained solely as grouping key |
| `class_id`, `label` | `dyslexia_class_label.csv` | Diagnostic target (`dyslexic` / `non-dyslexic`) | **Excluded**; stored separately in `etdd70_labels.parquet` |
| `trialid` | `fixations`, `saccades`, `metrics` | Had 2 values (`12` vs `15` in T1; `1` dyslexic subject differed) — hidden batch/session ID | **Excluded** as forbidden identifier |
| `stimfile` | All files | Single identical image per task across all 70 subjects (`s7_stimuli_t{1,4,5}.jpg`) | **Excluded** |
| `aoi`, `content`, `eye`, `eye_used`, `task` | `fixations`, `metrics` | Structural/task descriptors (`eye_used == 'b'` constant) | **Excluded** |

---

## 2. Verification of Zero Dataset-Wide Leakage Operations

- **No Dataset-Wide Scaling or Imputation:** `scale_features: false`, `impute_missing_values: false` in `configs/features/etdd70.yaml`.
- **No Dataset-Wide Feature Selection / SMOTE / PCA / Target Encoding:** Zero supervised selection or oversampling applied; all data-dependent transformations are deferred to inside CV training folds during Prompt 7A.
- **No Participant Duplication or Overlapping AOI Inflation:** Verified `70` unique rows (`1` row per participant); `subline` and `line` AOIs aggregated into distinct features rather than pooled.
- **Author Metrics Audit:** Verified all 14 `*_trial` author metrics are deterministic participant-task physical eye-movement counts/durations (`n_fix_trial`, `dwell_time_trial`, etc.) with zero label-dependent normalization.
