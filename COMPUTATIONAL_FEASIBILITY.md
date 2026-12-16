# Computational Feasibility Report

**Audit Date:** 2026-12-16

---

## 1. Verified Host System Specifications

- **OS:** Windows 11 (`Windows-11-10.0.26300-SP0`, AMD64)
- **CPU:** Intel64 Family 6 Model 186 Stepping 2 — **12 logical CPUs**
- **RAM:** **15.70 GB total** (3.75 GB available at audit time)
- **GPU / VRAM:** **NVIDIA GeForce RTX 4050 Laptop GPU** (6,141 MiB / ~6 GB VRAM)
- **Disk Space:** **59.59 GB free** / 475.65 GB total
- **Python:** **3.13.12** (`C:\Users\Garvit\miniconda3\python.exe`)
- **Conda Environments:** `base`, `osb-desktop`
- **Container / Linux Support:** `docker` **not installed**; **WSL2 available** (`wsl --status` rc=0, Default Version: 2).

---

## 2. Python 3.13.12 Dependency Compatibility

| Package | Status in `base` | Notes |
| :--- | :--- | :--- |
| `numpy` (2.2.6), `pandas` (2.3.3), `scipy` (1.15.3) | **Installed** | Compatible with Python 3.13 |
| `scikit-learn` (1.7.2), `lightgbm` (4.7.0), `pyarrow` (25.0.1) | **Installed** | Compatible with Python 3.13 |
| `nibabel` (5.4.2), `nilearn` (0.13.1), `tensorflow` (2.21.0), `pytest` (9.1.1) | **Installed** | Compatible with Python 3.13 |
| `xgboost`, `shap`, `imbalanced-learn`, `optuna` | **Not Installed** | Install in dedicated `dyslec-ml` conda/venv (Python 3.11–3.12 recommended for widest `shap`/`pymovements` wheel support) |
| `pybids`, `dipy`, `pymovements` | **Not Installed** | Install in isolated `dyslec-ml` / `dyslec-neuro` env |

---

## 3. External Neuroimaging Tools Assessment

- **`fMRIPrep`, `FreeSurfer`, `ANTs`, `QSIPrep`, `FSL`:** Native Linux tools; **not** natively supported on Windows.
- **Feasibility on Host:**
  - `docker` is not currently installed, but **WSL2 is available**.
  - **RAM bottleneck (15.7 GB):** Running `fMRIPrep` or `QSIPrep` on a 16 GB Windows+WSL2 host is tight (typically requires 12–16 GB RAM allocated to WSL2 with `--nthreads 4 --mem-mb 12000` and swap enabled, processing 1 subject at a time).
  - **Disk bottleneck (59.59 GB free):** Sufficient for `ds003126` (3.84 GB raw + ~15–20 GB temp) if scratch is cleaned per batch, **insufficient** for full `ds005577` (42.85 GB raw + ~50 GB temp) without external storage or HPC/cloud.
- **Recommendation:** Create an isolated conda environment (`dyslec-ml`, Python 3.11/3.12) without touching `base` or legacy `model/`. Use WSL2 + Docker/Apptainer (or HPC/cloud) for `fMRIPrep`/`FreeSurfer`/`QSIPrep` on `ds003126` and `ds005577`.
