# ds003126 Google Colab Single-Participant Pilot Report (Prompt 9B)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Target Pilot Participant:** `sub-047EPKL011005` (`configs/experiments/mri_pilot.yaml`)

---

## 1. Execution Status

- **Live `fMRIPrep 24.1.1` Pilot Execution (`sub-047EPKL011005`):** **`NOT RUN` (BLOCKED)**.
  1. Local workspace lacks a working Docker daemon / Apptainer runtime (`container.status == "BLOCKED"`), lacks `data/raw/ds003126/`, lacks a mounted FreeSurfer `license.txt`, and has only `11.62 GB` free disk.
  2. Live Google Colab notebook execution has not been launched interactively by the user, and `CONFIRM_FMRIPREP_PILOT = False` by default inside Section 12.

---

## 2. Verified Pilot Orchestration & Validation Logic (`PASS` on Dry-Run & Synthetic Derivative Validation)

- **Pilot Selection (`select_pilot_participant`):** Confirms `sub-047EPKL011005` eligibility in primary `task_fmri` (`1` T1w + `3` valid event-backed BOLD runs historically) and uses deterministic technical fallback (max valid runs, sorted ID) if unavailable — never performance-based.
- **Metadata & Confounds Pre-Flight (`Section 11`):** Explicitly checks `SliceTiming`, `fmap/`, `PhaseEncodingDirection`, and `RepetitionTime` (`2.34 s` historical) before constructing `FMRIPrepSpec` (`MNI152NLin2009cAsym:res-2`, `--notrack`).
- **Post-Run Derivative Validation (`validate_fmriprep_pilot_outputs`):** Tested on synthetic derivatives (`tests/unit/test_colab_mri_pilot.py`) verifying `sub-*.html`, `T1w` & `BOLD` MNI NIfTI readability via `nibabel`, brain masks, confound TSV availability (`trans_x`, `rot_x`, `framewise_displacement`, `dvars`, `a_comp_cor_*`, `cosine_*`), and SHA-256 checksums saved to `pilot_run_manifest.json`.
- **Failure & Resumability Guard:** Failed runs never auto-delete `work_dir` and never overwrite previously completed subjects (`fmriprep_pilot_status.json`).
