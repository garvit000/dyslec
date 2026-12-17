# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary

- `81759a2` – `b74856e`: Legacy EEG confusion-classification pipeline and `view_fmri.py`.
- `0c75484` – `ca700d0`: Scientific direction, repository audit, 8-layer architecture, 3-dataset alignment.
- `1aee730` & `19beb3b`: Prompt 3 dataset verification, licence audit, and MRI readiness.
- `371483c` & `555b8dd`: Prompt 4 acquisition and raw validation of `ETDD70` and `ds003126 v1.4.0`.
- `95b8c54` & `6ed2680`: Prompt 5 `ETDD70` preprocessing, `ds003126` eligibility audit, storage safety, hybrid configs.
- `5a17b25` & `51b6680`: Prompt 5.1 portable MRI runners, Colab template, and `ETDD70` zero-gaze QC audit.

---

## 2. Current Session Log (2026-12-18) — Prompt 6A: ETDD70 Feature Extraction & Leakage Audit

- Implemented `src/dyslec/features/{__init__,etdd70}.py`, `configs/features/etdd70.yaml`, `configs/experiments/etdd70_prompt7a_template.yaml`, `scripts/extract_etdd70_features.py`, and `tests/unit/test_etdd70_features.py`.
- Executed `extract_etdd70_features.py` locally (`43.388 s`, `1096.02 MB` peak traced memory, `513.71 KB` total outputs, `57.59 GB` free disk remaining).
- Generated `70`-participant tables (`35` dyslexic, `35` non-dyslexic): `33` features/task, `99` combined 3-task, `103` with contrasts, `12` separate QC/pupil features, `0` missing/inf values, `0` forbidden identifiers.
- Identified `3` constant columns (`*_n_between_line_regress_trial == 0`) and `26` redundant collinear pairs (`|r| >= 0.98`) for Stage C / in-fold handling in Prompt 7A.
- Manually cross-checked extracted features for subjects `1003` and `1009` against source Parquet files with exact agreement.
- Created `ETDD70_FEATURE_EXTRACTION_REPORT.md`, `FEATURE_DICTIONARY.md`, `FEATURE_LEAKAGE_AUDIT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped before model training or hyperparameter tuning; awaiting approval for **Prompt 7A**.
