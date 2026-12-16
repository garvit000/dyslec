# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary

- `81759a2` – `b74856e`: Legacy EEG confusion-classification pipeline, `view_fmri.py`, and dataset placeholders.
- `0c75484` – `ca700d0`: Scientific direction, repository audit, 8-layer foundation, and 3-dataset architecture revision.
- `1aee730` & `19beb3b`: Prompt 3 final dataset verification, licence audit, and MRI readiness.

---

## 2. Current Session Log (2026-12-17) — Prompt 4: Controlled Dataset Acquisition & Validation

- Updated `.gitignore` (preserving `.agent`) to exclude `data/` and `outputs/` from Git tracking.
- Implemented resumable HTTP download + MD5/SHA-256 verification (`src/dyslec/datasets/downloader.py`), `scripts/acquire_etdd70.py`, and `scripts/acquire_ds003126.py`.
- **Acquired & Validated `ETDD70`:** 6 source files MD5-verified, 4 zip archives passed `testzip()`, 840 real CSVs + 841 `._*` AppleDouble files identified, 70/70 participants (`35/35`) manifested.
- **Acquired & Validated `ds003126` v1.4.0:** Switched from stale S3 mirror (`v1.1.0`) to exact OpenNeuro CRN `v1.4.0` snapshot; 642 files SHA-256-verified (3.839 GB); 232/232 NIfTI files readable (`0` corrupted); identified **6 BOLD runs** missing `_events.tsv` (`sub-047EPKL011041` run-01, `sub-047EPKL011049` run-02, `sub-047EPKL012017` run-02, `sub-047EPKL012071` runs 01–03).
- Kept `taran_2024` as `BLOCKED_PENDING_PERMISSION` (not downloaded).
- Created `DATASET_ACQUISITION_REPORT.md`, `RAW_DATA_VALIDATION_REPORT.md`, `PARTICIPANT_MANIFEST_REPORT.md`, and updated `FINAL_STORAGE_PLAN.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped before preprocessing, feature extraction, or model training; awaiting approval for Prompt 5.
