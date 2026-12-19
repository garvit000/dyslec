# Dyslec Project Health and Architecture Audit (Prompt 8C)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Audit Date:** 2026-12-19 | **Branch:** `main` | **Pre-Audit HEAD:** `c9f357b`

---

## 1. Original Architecture Assessment & Module Responsibilities

The `dyslec` package (`src/dyslec/`, version `0.2.0`) implements a clean, modular, configuration-driven research pipeline without over-engineering:

| Module / Layer | Responsibility | Classification |
| :--- | :--- | :---: |
| `src/dyslec/config.py`, `logging_utils.py` | Pydantic-validated YAML loaders (`BaseConfig`, `DatasetConfig`, `ExperimentConfig`, `ExecutionEnvironmentConfig`) and structured logging. | **PASS** |
| `src/dyslec/datasets/` (`registry.py`, `downloader.py`, `manifest.py`, `validator.py`) | Dataset catalog, HTTP Range resumable downloader with MD5/SHA-256 verification, standardized 14-column participant manifest schema, BIDS/Taran/forbidden-feature validators. | **PASS** |
| `src/dyslec/preprocessing/` (`base.py`, `etdd70.py`, `ds003126.py`, `fmriprep_runner.py`, `storage.py`, `taran_2024.py`) | Resumable per-subject preprocessing state, AppleDouble (`._*`) filtering & ETDD70 cleaning, `ds003126` BIDS/NIfTI eligibility audit, portable Docker/Apptainer fMRIPrep runner, disk reserve/cleanup safety guard, and `taran_2024` permission guard. | **PASS** *(see Warning 1)* |
| `src/dyslec/features/etdd70.py` | Deterministic participant-level fixation, saccade, reading/AOI, and normalized cross-task contrast extraction; isolates `12` QC/pupil features and audits `0` leakage. | **PASS** |
| `src/dyslec/experiments/` (`splits.py`, `tracker.py`, `models.py`, `metrics.py`, `plotting.py`, `etdd70_runner.py`) | Deterministic `StratifiedGroupKFold` (`5×3`), run manifest tracking, leakage-safe sklearn pipelines (`CorrelationThresholdFilter`, `StandardScaler` on linear/SVM only), nested model selection, and plots. | **PASS** |
| `src/dyslec/experiments/prompt8b/` & `prompt8a/` | Prompt 8B (baselines, 7-way ablation, fold-local feature reduction, OFAT robustness, learning curves, calibration, bootstrap/paired stats) & Prompt 8A (fold-specific SHAP, held-out permutation importance, cross-fold stability, label-permutation runner). | **PASS** |
| `model/` (`Confused-EEG` legacy baseline) | Preserved standalone legacy Keras EEG confusion classifier & `view_fmri.py`; never mixed into dyslexia benchmarks. | **PASS** |

## 2. Data-Flow Integrity, Interfaces & Configuration Consistency

- **End-to-End Traceability:** `data/raw/etdd70/` → `data/manifests/etdd70_*.csv` → `data/processed/etdd70/` → `data/processed/etdd70/features/` (`etdd70_labels.parquet`, `etdd70_features_*.parquet`, `etdd70_qc_pupil_separate.parquet`) → `outputs/experiments/etdd70_prompt7a/` (`split_manifest.json`, `manifest.json`, `config_snapshot.yaml`, `reproducibility_manifest.json`, `pipelines/`, CSVs) → `outputs/experiments/etdd70_prompt8b/` & `outputs/experiments/etdd70_prompt8a/`.
- **Zero Circular Imports:** Verified all `35` submodules in `src/dyslec` import cleanly in arbitrary order with zero import-time execution side effects.
- **Configuration Ownership (`configs/`):**
  - `configs/base.yaml` & `configs/experiments/*.yaml` (`6` templates, `primary_metric: roc_auc` tested by `test_config.py`).
  - `configs/training/etdd70_prompt{7a,8a,8b}.yaml` cleanly separate active ETDD70 execution configs (`optimisation.primary_metric: balanced_accuracy` for Prompt 7A) without breaking `test_config.py`.
  - All `4` environment configs (`local_windows`, `hpc`, `cloud_vm`, `colab`) enforce `allow_cloud_upload: false`.

## 3. Dependency Health & Environment Audit

- **Core Active Environment (`Python 3.10.6`, `Windows-10-10.0.26200-SP0`):** `pyyaml 6.0.3`, `pydantic 2.12.5`, `numpy 2.1.3`, `pandas 2.2.3`, `scipy 1.15.3`, `scikit-learn 1.7.2`, `joblib 1.5.3`, `pyarrow 25.0.1`, `lightgbm 4.6.0`, `xgboost 3.2.0`, `shap 0.49.1`, `matplotlib 3.10.8`, `nibabel 5.4.2`, `optuna 4.8.0`, `pytest 9.0.3`.
- **Genuine Defect Fixed (`f03db67`):** `pyproject.toml` omitted `pyarrow` even though core ETDD70 preprocessing, feature extraction, training, and tests rely on Parquet I/O. Added `"pyarrow>=14.0"` to `pyproject.toml` `[project].dependencies`.
- **Non-Installed Optional Extras (Expected & Isolated):** `imblearn`, `seaborn`, `nilearn`, `pybids`, `dipy`, `pymovements`, `tensorflow`, `ruff` are not installed locally and are not required by active `src/dyslec` ETDD70 workflows.

## 4. Warnings & Deliberately Preserved Items

- **WARNING 1 (`preprocessing/__init__.py` eager `nibabel` import):** `src/dyslec/preprocessing/__init__.py` imports `ds003126.py` (`import nibabel as nib`), requiring `nibabel` even when only importing `ETDD70Preprocessor`. Left untouched because `nibabel==5.4.2` is installed locally and `preprocessing` passes all tests; documented for future optional-extra packaging.
- **WARNING 2 (`PYTHONPATH=src` for CLI scripts):** `pyproject.toml` configures `pythonpath = ["src", "."]` for `pytest`, whereas running `scripts/*.py` directly requires `PYTHONPATH=src` unless `dyslec` is editable-installed.
- **WARNING 3 (Legacy `README.md`):** Root `README.md` still documents the legacy `model/` (`Confused-EEG`) workflow; preserved untouched per preservation-first rules.
- **WARNING 4 (`ds003126` Raw MRI Data in Current Clone):** `data/raw/ds003126/` (gitignored, previously acquired on another workspace/drive) is not present in this local clone; `ds003126` scripts, configs, Docker/Apptainer runners, and synthetic tests remain fully intact and verified (`scripts/run_fmriprep_pilot.py` dry-run tested).

## 5. Project-Wide Regression & Integration Test Results

| Check | Status | Details |
| :--- | :---: | :--- |
| Full `pytest -v` (`tests/unit/*.py`) | **PASS** | **`46 passed in 70.83s`** (`0` failures, `0` skipped) across all `11` test modules (`config`, `manifest/downloader`, `registry/validator`, `splits`, `tracker`, `preprocessing/storage`, `portable_runners`, `etdd70_features`, `etdd70_training`, `etdd70_prompt8a`, `etdd70_prompt8b`, `project_health_audit`). |
| `src/dyslec` Submodule Import Walk | **PASS** | `35 / 35` submodules imported cleanly with `0` errors. |
| `py_compile` Across `src/`, `scripts/`, `tests/` | **PASS** | `58 / 58` Python files compiled cleanly. |
| All YAML Config Schema Checks | **PASS** | `base.yaml`, `3` dataset, `4` env, `6` experiment, and `3` training YAMLs validated. |
| Portable Entry-Point Smoke Checks | **PASS** | `scripts/colab_setup.py` and `scripts/run_fmriprep_pilot.py --env configs/environments/local_windows.yaml` (dry-run) succeeded cleanly. |
| Legacy `model/test_model.py` (`Confused-EEG`) | **NOT RUN** | Collection errored on missing optional `tensorflow` (`[dl]` extra); legacy `model/` left untouched. |
| `ds003126` Real Container `fMRIPrep` Execution | **NOT RUN** | Deferred to approved HPC/cloud environment per project scope (no Docker/FreeSurfer installed locally). |

## 6. Changes Made in Prompt 8C & Git History

- `f03db67` — `fix(deps): declare pyarrow>=14.0 in core dependencies for Parquet I/O` (`pyproject.toml`).
- `6b6a3e3` — `test: strengthen project-wide import, config, and ROC-AUC reconciliation checks` (`tests/unit/test_project_health_audit.py`).
- Final documentation commit (this phase) — `ETDD70_FINAL_RESEARCH_RESULTS.md`, `ETDD70_PROMPT8C_FINAL_AUDIT.md`, `ETDD70_PUBLICATION_READINESS_CHECKLIST.md`, `DYSLEC_PROJECT_HEALTH_AND_ARCHITECTURE_AUDIT.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- **Remaining Free Disk Space:** `12.08 GB` (no new datasets or large artifacts created in Prompt 8C).
- **Protected Stages Preserved:** All Prompt 7A, 8A, and 8B code, configs, manifests, and output checksums verified unchanged.
