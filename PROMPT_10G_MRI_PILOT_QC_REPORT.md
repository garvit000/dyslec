# Prompt 10G — Real MRI Pilot Results Recovery and QC Report (`sub-047EPKL011005`)

**Date:** 2026-12-25  
**Dataset:** OpenNeuro `ds003126` v1.4.0 (`CC0`)  
**Participant:** `sub-047EPKL011005` (single-subject Neurodesk Play pilot)  
**Overall Verdict:** **`PREPROCESSING_PIPELINE: PASS` | `MOTION_QC_GATE: FAIL (3/3 runs exceed prespecified pediatric motion threshold)`**

> **Scientific Integrity Note:** All metrics below were computed directly from the genuine `fMRIPrep 25.2.8` derivatives recovered from Neurodesk Play. Prespecified QC thresholds (`mean FD <= 0.5 mm`, `FD > 0.5 mm` outliers `<= 25.0%`) were applied strictly without modification or post-hoc relaxation.

---

## 1. Archive Integrity, Safety Audit & Extraction

| Field | Verified Value |
|---|---|
| Archive Path | `sub-047EPKL011005_fmriprep-25.2.8_pilot.tar.gz` |
| Compressed Size | `1,756,842,114` bytes (`1.636 GiB`) |
| Uncompressed Size | `1,766,383,169` bytes (`1.645 GiB`) |
| Archive SHA-256 | `a782b35a7ca6532a769caf789e9907edac5101fe5d50f026f57020819b7acc92` |
| Members Inspected | `110` total (`101` files, `9` directories, `0` symlinks/hardlinks/devices) |
| Unsafe Paths Detected | **`0`** (zero absolute paths, zero `..`, zero path escapes) |
| Extraction Target | `data/processed/ds003126/fmriprep_pilot/` (gitignored; non-overwrite mode) |
| Extraction Result | **`101` files, `9` directories extracted cleanly** |
| Original Archive | Preserved untouched (not deleted) |

---

## 2. Verified `fMRIPrep` Version & Actual Processing Configuration

Confirmed from both `sub-047EPKL011005.html` (`78,976` bytes, **`No errors to report!`**) and `sub-047EPKL011005/ses-1-2/log/20261223-214504_63010040-0d1d-4166-a33b-353efb2d3059/fmriprep.toml`:

- **fMRIPrep Version:** **`25.2.8`** (LTS, unflagged)
- **Run UUID:** `20261223-214504_63010040-0d1d-4166-a33b-353efb2d3059`
- **FreeSurfer `SUBJECTS_DIR`:** `/home/jovyan/freesurfer-subjects-dir` (`--fs-no-reconall`: FreeSurfer surface reconstruction **not run**)
- **Output Spaces:** `MNI152NLin2009cAsym:res-2` (`2.0 × 2.0 × 2.0 mm`)
- **Ignored Steps:** `[]` (**none**)
- **Slice-Timing Correction:** **Applied** on all 3 runs (`slice_time_ref = 0.5`, verified `SliceTimingCorrected: true` in all 3 `desc-preproc_bold.json` sidecars and `desc-summary_bold.html`)
- **Susceptibility Distortion Correction:** None (no fieldmaps in `ds003126`)
- **Registration:** FSL `flirt` with boundary-based registration (BBR) metric, 6 DOF
- **Compute Allocation:** `nprocs = 2`, `omp_nthreads = 2`, `memory_gb = 8.0` (on `28.7 GB` Neurodesk host RAM)
- **QC Visual Assets:** `17` SVG figures (`14,682,666` bytes) preserved in `data/processed/ds003126/fmriprep_pilot/sub-047EPKL011005/figures/` (carpetplots, compcorvar, confoundcorr, coreg, rois, dseg, MNI normalization)

---

## 3. Anatomical Derivatives Verification (`ses-1/anat`)

All `7` checked anatomical NIfTI derivatives passed `MRIQualityController.check_nifti_image()`:

| Derivative | Valid | Shape | Zooms (mm) | Size (bytes) |
|---|:---:|---|---|---:|
| `desc-preproc_T1w.nii.gz` | PASS | `(176, 224, 224)` | `(1.0, 1.0, 1.0)` | `23,583,932` |
| `space-MNI152NLin2009cAsym_res-2_desc-preproc_T1w.nii.gz` | PASS | `(97, 115, 97)` | `(2.0, 2.0, 2.0)` | `1,035,466` |
| `desc-brain_mask.nii.gz` | PASS | `(176, 224, 224)` | `(1.0, 1.0, 1.0)` | `49,452` |
| `space-MNI152NLin2009cAsym_res-2_desc-brain_mask.nii.gz` | PASS | `(97, 115, 97)` | `(2.0, 2.0, 2.0)` | `11,005` |
| `label-GM_probseg.nii.gz` | PASS | `(176, 224, 224)` | `(1.0, 1.0, 1.0)` | `1,300,126` |
| `label-WM_probseg.nii.gz` | PASS | `(176, 224, 224)` | `(1.0, 1.0, 1.0)` | `932,714` |
| `label-CSF_probseg.nii.gz` | PASS | `(176, 224, 224)` | `(1.0, 1.0, 1.0)` | `561,450` |

---

## 4. Functional Runs, Confounds & Quantitative Head-Motion QC (`ses-2/func`)

**Prespecified Thresholds (`MRIQCThresholds` / `configs/preprocessing/ds003126.yaml`):**
- `max_mean_fd_mm = 0.5`
- `fd_spike_threshold_mm = 0.5`
- `max_fd_outlier_pct = 25.0%`

| Run | BOLD Shape | TR (s) | STC | Confounds (rows × cols) | Events Rows | Valid FD `n` | Mean FD (mm) | Median FD (mm) | SD FD (mm) | Max FD (mm) | Outliers `>0.5 mm` | Outliers `>0.2 mm` | `a_comp_cor` | QC Status |
|---|---|---:|:---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| `run-01` | `(97, 115, 97, 130)` | `2.34` | `true` | `130 × 160` | `82` | `129` | `0.4401` | `0.3651` | `0.3159` | `1.8840` | `40` (**`31.01%`**) | `100` (`77.52%`) | `17` | **FAIL** (`>25%` spikes) |
| `run-02` | `(97, 115, 97, 130)` | `2.34` | `true` | `130 × 174` | `82` | `129` | **`0.5749`** | `0.4892` | `0.3674` | `2.0185` | `62` (**`48.06%`**) | `114` (`88.37%`) | `15` | **FAIL** (mean & `%`) |
| `run-03` | `(97, 115, 97, 123)` | `2.34` | `true` | `123 × 175` | `82` | `122` | **`0.6073`** | `0.5124` | `0.3931` | `2.4557` | `64` (**`52.46%`**) | `116` (`95.08%`) | `14` | **FAIL** (mean & `%`) |

*(Note: `run-01` also lists `1` non-steady-state volume in `desc-summary_bold.html`, while `run-02` and `run-03` list `0`; all 3 runs passed NIfTI header, mask, events TSV, and confound schema checks with `0` warnings and `0` missing columns.)*

---

## 5. `MRIQualityController` Summary & Saved Provenance Outputs

- **Counts by severity:** `ERROR = 3`, `WARNING = 0`, `INFO = 0`
- **Counts by code:** `EXCESSIVE_HEAD_MOTION: 3` (`run-01`, `run-02`, `run-03`)
- **Saved local QC artifacts (gitignored under `outputs/preprocessing/ds003126/fmriprep_pilot_qc/`):**
  - `mri_qc_findings.csv`
  - `mri_qc_summary.json`
  - `mri_qc_summary.md`
  - `per_run_motion_and_qc.csv`
  - `anatomical_derivatives_check.csv`
  - `pilot_provenance.json`

---

## 6. Frozen `ETDD70` Integrity Verification

`verify-etdd70` (exit `0`): **`6 / 6` checksums match unchanged**:
- `7A_results`: `ced438a7efbd80ef` (`match: true`)
- `7A_splits`: `8d307d66bce9949c` (`match: true`)
- `8A_perm`: `b2e4bc3aa3f12d1e` (`match: true`)
- `8A_shap`: `f45d2b93e810d3c3` (`match: true`)
- `8B_boot`: `1299b647716258a8` (`match: true`)
- `8B_paired`: `73db5abbd389fb92` (`match: true`)

---

## 7. Interpretation & Next Steps

1. **Technical Validation — `PASS`:** Neurodesk Play successfully executed **real `fMRIPrep 25.2.8`**, produced complete anatomical and functional derivatives in `MNI152NLin2009cAsym:res-2`, applied **slice-timing correction** across all three runs, generated clean confounds/QC SVGs, and exited with `No errors to report!`.
2. **Participant Motion QC — `FAIL` (Expected Pediatric Finding):** All 3 functional runs for `sub-047EPKL011005` exceed the prespecified pediatric motion threshold (`max_fd_outlier_pct = 25%`; runs 02–03 also exceed `max_mean_fd_mm = 0.5 mm`). This participant should be **excluded from primary task-fMRI modelling** (while retaining T1w for anatomical checks if visually inspected via `sub-047EPKL011005.html`).
3. **Recommended Next Action:** Before scaling to the full primary cohort (`42` sMRI / `41` task-fMRI), visually inspect `data/processed/ds003126/fmriprep_pilot/sub-047EPKL011005.html` (registration/carpetplots) and note that `OpenNeuroDerivatives/ds003126-mriqc` is publicly available to pre-screen low-motion pediatric subjects before committing Neurodesk compute time.
4. **Constraints Honored:** No `fMRIPrep` reruns, no model retraining, no file deletions, and no raw MRI data pushed.
