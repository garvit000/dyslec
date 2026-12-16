# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary

- `81759a2` – `b74856e`: Legacy EEG confusion-classification pipeline, `view_fmri.py`, and dataset placeholders.
- `0c75484`: `docs: establish scientific direction, literature review, and research questions`.
- `82a6e08`: `docs: add repository audit, existing architecture, status, and dev log`.

---

## 2. Current Session Log (2026-12-16) — Architecture Revision & Foundation

### Architecture Review Corrections Applied
- Preserved `model/` untouched and kept `.gitignore` modifications intact.
- Marked all 4 datasets (`ETDD70` Zenodo `17513247`, `ds003126` v1.4.0, `Figshare` `10.6084/m9.figshare.c.3521379`, `ds005577`) as `provisional_unverified`.
- Strengthened neuroimaging preprocessing specifications (derivative inspection, `fMRIPrep`, `FreeSurfer`/`ANTs`, `QSIPrep`/`FSL`/`DIPY`, ICV/confound handling, justified diffusion modelling).
- Standardised 5×3 participant-level nested CV (`StratifiedGroupKFold`), Stages A–E iterative optimisation (~20–30 trials), disabled-by-default augmentation, research control experiments, `roc_auc` primary metric, and Tables 1–12 (CSV/MD/LaTeX).

### Initial Software Foundation Created
- `pyproject.toml`, `environments/neuroimaging.Dockerfile`, `environments/README.md`
- `configs/base.yaml`, `configs/datasets/{etdd70,figshare_risk,ds003126,ds005577}.yaml`, `configs/experiments/{baseline_vs_optimised,feature_ablation,augmentation_ablation,control_experiments}.yaml`
- `src/dyslec/{__init__,config,logging_utils}.py`
- `src/dyslec/datasets/{__init__,registry,validator}.py`
- `src/dyslec/experiments/{__init__,splits,tracker}.py`
- `tests/unit/{test_config,test_registry_and_validator,test_splits,test_tracker}.py`
- Updated `SYSTEM_ARCHITECTURE.md`, `EXPERIMENT_METHODOLOGY.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`

### Verification
- Ran `python -m pytest tests/unit -v`: **12 passed in 1.78s** (Python 3.13.12, pytest 9.1.1).
- No large datasets downloaded, no MRI preprocessing run, and no real models trained.
