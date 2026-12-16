# Computational, Disk, and Environment Requirements

Before downloading datasets or running neuroimaging preprocessing, verify local resources against the estimates below (provisional until Stage 3 dataset audit):

| Dataset / Stage | Estimated Disk | Recommended RAM | External Tooling |
| :--- | :--- | :--- | :--- |
| `ETDD70` (Eye-Tracking) | ~2 GB | 8 GB | Python + `pymovements` |
| `Figshare` (Reading-Risk Eye-Tracking) | ~1 GB | 8 GB | Python + `pandas`/`scipy` |
| `ds003126` (Child fMRI + T1w) | ~25 GB (raw + derivatives) | 16–32 GB | `nilearn`, `nibabel`, `pybids`; `nipreps/fmriprep` & FreeSurfer/ANTs if raw preprocessing is required |
| `ds005577` (Adult T1w + DWI + fMRI) | ~45 GB (raw + derivatives) | 32 GB+ | `nilearn`, `dipy`, `pybids`; `nipreps/fmriprep`, `pennbbl/qsiprep` / FSL / FreeSurfer if raw preprocessing is required |
| Tabular ML, Nested CV, SHAP (`dyslec`) | < 2 GB outputs | 8–16 GB | `pyproject.toml` (`pip install -e ".[ml,dev]"`) |
