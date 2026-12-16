# Feature Extraction Plan

> **Note:** No features have been extracted yet. All feature groups below are **proposed** and pending Stage 4 dataset download and preprocessing.

---

## Table 3: Proposed Feature Groups and Extraction Feasibility

| Dataset | Feature Group | Proposed Features | Required Source Files | Required Preprocessing & Tools | Scientific Justification | Compute Cost | Feasibility Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `etdd70` | Fixation, Saccade, Regression, Global | Fixation duration/count, saccade amplitude/velocity, regressions, revisits, reading time per task | `data.zip` (`*_fixations.csv`, `*_saccades.csv`, `*_metrics.csv`, `*_rois.csv`) | Missing/blink QC, participant-task aggregation (`pandas`, `pymovements`) | Oculomotor decoding & phonological bottlenecks in reading | Low (<10 min CPU) | **Feasible** (precomputed + raw available) |
| `figshare_risk` | Gaze / Fixation / Saccade | Fixation/saccade/reading-rate summaries | `Recording Data.zip` | Parse internal format, blink/artifact QC (`pandas`, `scipy`) | Screening high-risk vs. low-risk reading patterns | Low (<10 min CPU) | **Pending zip inspection** |
| `ds003126` | fMRI Task GLM & ROI Activation | Word vs. pseudohomophone & reading > baseline ROI beta contrasts (VWFA, IFG, temporoparietal) | `sub-*/func/*_bold.nii.gz`, `*_events.tsv`, `sub-*/anat/*_T1w.nii.gz` | `fMRIPrep` (motion, registration, confounds, QC) + first-level GLM (`nilearn`) | Left-hemisphere reading network & SpD vs. dyslexia dissociation | High (WSL2/Docker, ~1–2h/subject) | **Feasible with WSL2/Docker** |
| `ds003126` | sMRI Morphometry | Regional cortical thickness, surface area, GM volumes (+ ICV adjustment) | `sub-*/anat/*_T1w.nii.gz` | `FreeSurfer` / `ANTs` cortical reconstruction + QC | Structural neuroanatomical correlates of dyslexia | High (WSL2/Docker, ~4–8h/subject) | **Feasible with WSL2/Docker** |
| `ds005577` | fMRI Task Contrasts | Contrasts for `wgen`, `rhyme`, `read` tasks in reading-network ROIs | `sub-*/func/*_bold.nii.gz`, `*_events.tsv`, `fmap/` | `fMRIPrep` (with fieldmap distortion correction) + GLM (`nilearn`) | Adult phonological, lexical & fluency neural markers | Very High (70 subjects × 3 tasks) | **Disk/Compute-Constrained** (requires external storage/HPC) |
| `ds005577` | sMRI & Multi-Shell dMRI | T1w morphometry (+ ICV); multi-shell FA/MD tract profiles (arcuate fasciculus, ILF, SLF) | `sub-*/anat/*_T1w.nii.gz`, `sub-*/dwi/*` (`b=0,1200,3000`, P-A b0) | `FreeSurfer`; `QSIPrep`/`FSL`/`DIPY` (EPI distortion/eddy correction + multi-shell model, **not** naive single-shell DTI on high-$b$) | Disrupted white-matter reading tracts (Cui et al., 2016) | Very High | **Disk/Compute-Constrained** (requires external storage/HPC) |
