# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary

- `81759a2` – `b74856e`: Legacy EEG confusion-classification pipeline, `view_fmri.py`, and dataset placeholders.
- `0c75484`: `docs: establish scientific direction, literature review, and research questions`.
- `82a6e08`: `docs: add repository audit, existing architecture, status, and dev log`.
- `0730faa`: `chore: add pyproject, environments, and configuration schemas`.
- `0e2de14`: `feat: implement dyslec package foundation and unit tests`.
- `2bcabb4`: `docs: add system architecture, experiment methodology, and update status/log`.
- `20f7058`: `feat(datasets): add manifest schema, download planner, BIDS checks, and Stage 3 tests`.
- `37eccca`: `docs(stage3): add dataset audit, acquisition plan, feasibility, and feature plan`.
- `ca700d0`: `docs: revise architecture and roadmap for 3 finalised datasets`.

---

## 2. Current Session Log (2026-12-17) — Prompt 3: Final Dataset Verification & Acquisition Readiness

- Retired `ds005577.yaml` and `figshare_risk.yaml` from `configs/datasets/`; added `taran_2024.yaml`.
- Updated `src/dyslec/config.py`, `downloader.py`, `validator.py` (`check_taran_connectivity_structure`), and `tests/unit/` (19 passed, 3 skipped).
- Verified `taran_2024` commit (`5e189f714d1409ce5c8a9f9c5f570b31adf58a9d`, ~37.6 MB) and `README.md` via GitHub API; marked `BLOCKED_PENDING_AUTHOR_CLARIFICATION` due to `License: None` and restricted pediatric data availability in *Cortex* (2024).
- Reconfirmed `ds003126` v1.4.0 (`sub-047EPKL012017` run 2 missing events by design; primary binary `dyslexia` vs `TD`, `SpD` separate) and `ETDD70` (148.69 MB, 70 participants, CC-BY-4.0).
- Created `FINAL_DATASET_VERIFICATION.md`, `FINAL_STORAGE_PLAN.md`, `DATASET_LICENSE_AUDIT.md`, `MRI_PREPROCESSING_READINESS.md`, and updated `dataset_summary.csv`, `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped before downloading datasets, preprocessing, feature extraction, or training; awaiting approval for Prompt 4.
