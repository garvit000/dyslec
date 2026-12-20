# Real MRI Preprocessing Report (`ds003126` v1.4.0 — Prompt 10)

**Date:** 2026-12-20 | **Derivatives Ledger:** [REAL_MRI_DERIVATIVES_MANIFEST.csv](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/REAL_MRI_DERIVATIVES_MANIFEST.csv)

---

## 1. Honest Execution Status (Zero Fake Derivatives)

| Pipeline Stage | Status | Exact Explanation |
| :--- | :---: | :--- |
| **Stage 3: Anatomical MRI Preprocessing (`T1w` Bias/Brain/Seg/Norm/FreeSurfer)** | **`BLOCKED`** | Cannot run `nipreps/fmriprep:24.1.1` / `FreeSurfer recon-all` locally (Docker daemon inaccessible, `Apptainer`/`FreeSurfer`/`ANTs` missing, `13.77 GB` free disk) or remotely (`NSG-R` & `Kaggle` credentials not configured). **0 subjects processed.** |
| **Stage 4: Functional MRI Preprocessing (`BOLD` Motion/Slice/SDC/Reg/Confounds)** | **`BLOCKED`** | Same external container & credential blockers (`REAL_MRI_DERIVATIVES_MANIFEST.csv` records `derivatives_generated = False`). **0 runs processed.** |

---

## 2. Live Metadata Calibration Applied to Future Preprocessing Command
By inspecting live `ds003126 v1.4.0` CRN metadata (`task-read_bold.json` & BIDS trees), two previously open preprocessing parameters are now resolved empirically:
1. **`SliceTiming` Missing (`--ignore slicetiming` Required):** Root `task-read_bold.json` has `RepetitionTime = 2.34 s` and `dcmmeta_slice_dim = 2`, **without** a `SliceTiming` vector. Future `fMRIPrep 24.1.1` runs must pass `--ignore slicetiming` rather than fabricating slice timing offsets.
2. **No `fmap/` Directory (`has_fmap_directory = False`), Phase-Encoding Present (`"j-"`, `TotalReadoutTime = 0.0409508 s`):** Direct fieldmap susceptibility distortion correction is impossible; future pilot runs on NSG/HPC will document either no-SDC or explicitly tested `--use-syn-sdc`.
3. **Resumable BIDS Packaging Implemented:** `package_bids_subset_for_nsg()` (`src/dyslec/preprocessing/prompt10_mri.py`) and `AntigravityExecutionController.submit_nsg_job()` are ready to dispatch single-subject `.zip` archives once `NSG-R` + FreeSurfer `license.txt` are provided.
