# ds003126 Updated Execution Blockers (Revised Prompt 9C)

**Date:** 2026-12-20 | **Post-Revision State:** Kaggle-First Software & Notebooks Ready Locally; Cloud Credentials & Containerized Preprocessing External Dependencies Remain

---

## 1. Current Blockers (`BLOCKED_BY_EXTERNAL_DEPENDENCY` / `FUTURE_RESEARCH_WORK`)

1. **Nested Container Restriction on Kaggle & Colab Free (`BLOCKED_BY_EXTERNAL_DEPENDENCY`):**
   - Neither standard Kaggle Notebooks nor Google Colab Free exposes `/var/run/docker.sock` or Linux user-namespace Apptainer execution for `nipreps/fmriprep:24.1.1`.
2. **External Account & Verification Prerequisites (`BLOCKED_BY_EXTERNAL_DEPENDENCY`):**
   - Kaggle **phone verification** required to toggle **Internet ON** inside Kaggle Notebooks.
   - GitHub **`git push origin main`** required so Kaggle Notebooks can `git clone` commits from `993b5d7` through revised Prompt 9C (`4f95b60`, `c2553a5`, `7b65a16`, `60dc907`, + this doc commit).
   - Free academic/student **Neuroscience Gateway (`nsgportal.org`)** (or institutional Apptainer HPC) registration required for Singularity-backed FreeSurfer / `fMRIPrep` execution.
   - Private registered **FreeSurfer `license.txt`** required for cortical surface reconstruction (`Family S1`).
3. **Live Cloud Runtime & Real `ds003126` Verification (`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`):**
   - Live Kaggle session diagnostics and OpenNeuro download into `/kaggle/tmp` remain unexecuted until the user runs `Kaggle_Runtime_Diagnostics.ipynb` and sets `CONFIRM_OPENNEURO_DOWNLOAD = True`.
4. **Volumetric Atlas Masker Bridge (`NOT_IMPLEMENTED`):**
   - `NiftiLabelsMasker` bridge for `Family S2` GM probability and `Family F1` 4D preprocessed NIfTI -> ROI time-series extraction requires real `fMRIPrep` outputs and `nilearn` in Kaggle/cloud runtime.
