# Preprocessing & Hybrid Execution Architecture (Stage 5)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-18

---

## 1. Modular Preprocessing Architecture (`src/dyslec/preprocessing/`)

All dataset preprocessing lives inside reusable Python modules—never duplicated inside notebooks—driven by central YAML configurations (`configs/preprocessing/*.yaml` and `configs/environments/*.yaml`):

| Module | Responsibility |
| :--- | :--- |
| `base.py` | `BasePreprocessor`, `ParticipantProcessingState` JSON checkpointing for resumable execution |
| `storage.py` | `StorageManager`: protected-path guards, allowlisted temp cleanup, dry-run default, disk reserve checks, JSONL audit log |
| `etdd70.py` | `ETDD70Preprocessor`: verifies & excludes macOS AppleDouble (`._*`), validates raw/fixations/saccades/metrics, writes per-task Parquet + QC reports |
| `ds003126.py` | `build_ds003126_eligibility_manifests`: builds participant-level and run-level eligibility manifests & BIDS NIfTI metadata QC |
| `taran_2024.py` | `Taran2024Preprocessor`: guarded stub raising `PermissionError` while `BLOCKED_PENDING_PERMISSION` |

---

## 2. Hybrid Local, Google Colab, and HPC Execution Architecture

Environment portability is controlled via `configs/environments/{local_windows,colab,hpc}.yaml` (`ExecutionEnvironmentConfig` in `src/dyslec/config.py`), sharing identical random seeds (`42`), 5×3 nested `StratifiedGroupKFold` splits, and checkpoint schemas.

| Criterion | Local Windows 11 / WSL2 | Google Colab (Free / Pro) | HPC / Dedicated Cloud Linux VM |
| :--- | :--- | :--- | :--- |
| **Workload Fit** | `ETDD70` preprocessing, unit tests, small tabular ML | Feature extraction (from derivatives), ML training & hyperparameter tuning | **Primary MRI preprocessing (`ds003126` `fMRIPrep` + `FreeSurfer`)** |
| **CPU / RAM** | 12 logical CPUs, **15.70 GB RAM** (tight for `fMRIPrep`) | 2–8 vCPUs, 12–51 GB RAM | **16–64+ cores, 48–128+ GB RAM** |
| **GPU** | RTX 4050 (6 GB VRAM; does not accelerate CPU `fMRIPrep`) | T4 / L4 / A100 (useful for DL/GPU tuning, not `fMRIPrep`) | Optional (CPU-bound MRI preprocessing) |
| **Storage** | **51.53 GB free** (tight for Docker + WSL2 + `fMRIPrep`) | Ephemeral local + Google Drive (quota-limited) | **100+ GB high-speed scratch** |
| **Cost** | \$0 | \$0 (Free) / ~\$10–50/mo (Pro) | Institutional \$0 or pay-as-you-go VM |
| **Persistence** | Full local persistence | Timeout disconnects (needs Drive checkpointing) | Persistent batch jobs (Slurm) |
| **Data-Use & Privacy** | Local-only (highest control) | **Requires explicit approval & licence check before uploading participant data** (`allow_cloud_upload: false` by default) | Institutional/private controlled storage |
| **Reproducibility** | Pinned `pyproject.toml` + YAML | Must install `dyslec` package from repo; no notebook-only logic | Pinned Singularity/Apptainer `nipreps/fmriprep:24.1.1` + YAML |

**Planned Colab Workflow (Subsequent Stages):** Thin Colab notebooks will mount Drive/repo, `pip install -e .`, load `configs/environments/colab.yaml`, and call `dyslec` modules directly to execute feature-matrix ML training and nested-CV tuning—only after confirming data-use permissions and user approval before transferring any participant-level data.
