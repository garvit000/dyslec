# ds003126 MRI Feature Extraction Design (Prompt 9A — Design Only, No Features Extracted)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-19 | **Status:** Planned Architecture (Awaiting `fMRIPrep` Derivatives)

---

## 1. Structural MRI (`T1w`) Feature Families

### Family S1: FreeSurfer Cortical & Subcortical Morphometry *(Requires Full `recon-all`)*
1. **Scientific Rationale:** Reading-network structural differences in left-hemisphere temporoparietal, occipitotemporal (fusiform/VWFA), and inferior frontal regions, plus cerebellar/subcortical volume asymmetries.
2. **Required Input:** `sub-*/anat/*_T1w.nii.gz` (`N=42` primary `TD`/`DL`, `N=16` exploratory `SpD`).
3. **Required Preprocessing Output:** `fMRIPrep` + `FreeSurfer` `sourcedata/freesurfer/sub-*/stats/{lh,rh}.aparc.stats` and `aseg.stats`.
4. **Atlas / Reference Space:** Desikan–Killiany (`aparc`, `68` cortical regions × thickness & surface area) + `aseg` subcortical volumes + `EstimatedTotalIntraCranialVol` (`eTIV`).
5. **Extraction Method:** Parse FreeSurfer regional thickness, surface area, and subcortical volumes; record `eTIV` separately or adjust **exclusively inside CV training folds** (never dataset-wide ICV regression!).
6. **Expected Feature-Table Structure:** `1` row per participant (`42 × P_smri` primary; `16 × P_smri` exploratory `SpD`), separate label table (`subject_id`, `group`).
7. **QC Criteria:** FreeSurfer Euler number / visual surface QC pass; no missing regions.
8. **Missing-Data Handling:** Preserve NaNs during extraction; fold-local median imputation if needed.
9. **Leakage Prevention:** Zero global scaling, zero global ICV residualization, zero group/age leakage.
10. **Limitations:** Unavailable if `--fs-no-reconall` fallback is used on constrained hardware.

### Family S2: Volumetric MNI Grey-Matter / Tissue Density *(Volume-Compatible Fallback)*
1. **Scientific Rationale:** Regional grey-matter volume/probability across reading and cerebellar atlases without requiring surface reconstruction.
2. **Required Input / Preprocessing Output:** `fMRIPrep` `sub-*_space-MNI152NLin2009cAsym_res-2_label-GM_probseg.nii.gz`.
3. **Atlas / Extraction Method:** Harvard–Oxford / Schaefer-100 / AAL regional mean GM probability via `nilearn.maskers.NiftiLabelsMasker` (or modulated VBM if justified), plus total brain/GM volume as fold-local confound.
4. **QC, Missingness & Leakage:** Visual T1-to-MNI registration pass; `1` row per participant; no dataset-wide smoothing/scaling across subjects.
5. **Limitations:** Lower laminar/geometric specificity than cortical thickness vs. surface area; partial-volume sensitivity in pediatric brains.

---

## 2. Functional MRI (`task-read` BOLD) Feature Families

### Family F1: First-Level Task-fMRI GLM Activation Contrasts *(Primary fMRI Family)*
1. **Scientific Rationale:** Task-evoked reading-network engagement during phonological/lexical processing (`word`, `pseudoword`/reading contrasts defined strictly by verified `*_events.tsv` trial types).
2. **Required Input / Preprocessing Output:** Preprocessed `sub-*_task-read_run-*_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz`, `_desc-brain_mask.nii.gz`, `_desc-confounds_timeseries.tsv`, and raw BIDS `*_events.tsv` (`N=41` primary `TD`/`DL` with `>=1` valid run).
3. **Atlas / Reference Space:** `MNI152NLin2009cAsym:res-2`, Schaefer-100 (or targeted literature ROIs: left VWFA, left IFG, left STG/MTG, IPL + bilateral homologues) via `NiftiLabelsMasker` / `NiftiSpheresMasker`.
4. **Extraction Method:** Run-level `nilearn.glm.first_level.FirstLevelModel` (`t_r=2.34`, HRF `glover`/`spm`, `24` motion + `aCompCor` + cosine drift confounds, run-level spatial smoothing `6 mm` FWHM) → fixed-effects pooling (`compute_fixed_effects`) across each participant's `1–3` valid runs → extract mean beta / z-stat per ROI.
5. **Expected Feature-Table Structure:** `41 × P_fmri` participant-level matrix (`1` row/participant, never `168` run rows treated as independent samples!).
6. **QC Criteria:** `mean FD <= 0.5 mm`, `<= 25%` outlier volumes, valid `*_events.tsv` trial types verified.
7. **Missing-Data & Leakage Prevention:** Runs without `_events.tsv` excluded (`6` runs); participant-level aggregation uses only that participant's runs and confounds—zero cross-subject normalization.
8. **Limitations:** Unverified exact trial-type contrast definitions until `_events.tsv` files are inspected on the target host; small `N=41` limits feature count (requires targeted ROI set or strong fold-local regularisation).

### Family F2: Exploratory Task-Regressed Functional Connectivity *(Conditional Secondary)*
1. **Scientific Rationale:** Functional coupling among reading and attention networks after regressing out task-evoked responses + motion/aCompCor confounds.
2. **Required Inputs & Extraction:** Residualized BOLD time series from Family F1 (or nuisance-regressed valid runs), Schaefer-100 / Power-264 atlas parcellation (`NiftiLabelsMasker`), Fisher-$z$ Pearson/partial correlation matrix upper triangle.
3. **Limitations & Marking:** High dimensionality (`4,950` edges for 100 ROIs vs. `N=41`!) makes full connectomes severely prone to overfitting; must only be tested with heavy regularisation or low-dimensional network averages (e.g., `7` Yeo network summaries), strictly labeled **exploratory** and **not** equivalent to resting-state connectivity.

---

## 3. Unsupported / Deferred Features
- **Diffusion MRI (dMRI / Tractography):** **UNSUPPORTED** (`ds003126` contains T1w + task-BOLD only; no DWI acquisitions).
- **Direct Resting-State Connectivity:** **UNSUPPORTED** in `ds003126` (all BOLD runs are task-`read`, not resting-state).
