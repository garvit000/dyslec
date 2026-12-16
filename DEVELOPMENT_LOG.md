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

---

## 2. Current Session Log (2026-12-17) — Revised 3-Dataset Audit

- Finalised dataset scope to 3 datasets: `ds003126` v1.4.0 (reusing Stage 3 verification), `Taran et al. (2024)` (`yastrip/ml-dyslexia-cortex`, ~37.6 MB verified via GitHub API), and `ETDD70` (reusing Stage 3 verification).
- Ran full repository test suite (`python -m pytest tests/unit model/test_model.py -v`): **18 passed, 3 skipped in 8.89s**.
- Updated `SYSTEM_ARCHITECTURE.md`, `PROJECT_STATUS.md`, and `DEVELOPMENT_LOG.md`.
- Stopped without downloading datasets, running MRI preprocessing, or training models; awaiting approval.
