# ds003126 MRI Remaining Blockers & Pre-Research Checklist (Prompt 9C)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Post-Prompt 9C State:** Offline Software & Validation Complete; Real MRI Processing Blocked Locally

---

## 1. Remaining Blockers Preventing Real MRI Execution

1. **Container & Neuroimaging Runtime (`BLOCKED_BY_EXTERNAL_DEPENDENCY`):**
   - Local Windows host (`11.62 GB` free disk, `7.70 GB` RAM detected, `Docker 28.4.0` daemon inaccessible, `apptainer`/`singularity`/`fmriprep`/`freesurfer`/`nilearn`/`bids-validator` missing) and unprivileged standard Google Colab cannot execute `nipreps/fmriprep:24.1.1` + `FreeSurfer recon-all`.
2. **Real Raw `ds003126 v1.4.0` Data Not Mounted Locally (`NOT_RUN`):**
   - Intentionally not downloaded (`3.839 GB`) during offline Prompt 9C.
3. **Missing Academic FreeSurfer `license.txt` (`BLOCKED_BY_EXTERNAL_DEPENDENCY`):**
   - Must be obtained and mounted privately on the approved Linux execution host (never committed).
4. **Unimplemented Real-Derivative Atlas Wrappers (`NOT_IMPLEMENTED`):**
   - Volumetric `nilearn` `NiftiLabelsMasker` bridge from real `fMRIPrep` `GM_probseg` (`S2`) and preprocessed `BOLD` volumes (`F1`) into `TaskFMRIFeatureExtractor` `roi_timeseries` / `S2` tables requires an installed `nilearn` environment and verified real `_events.tsv` trial-type labels from `ds003126 v1.4.0`.

---

## 2. Exact Steps Required Before Real MRI Research Can Begin (`FUTURE_RESEARCH_WORK`)

1. Provision an approved container-capable Linux host (`Slurm HPC + Apptainer` via `configs/environments/hpc.yaml` or `Ubuntu Cloud VM + Docker` via `configs/environments/cloud_vm.yaml`, `>= 60–100 GB` free storage, `>= 32 GB` RAM).
2. Place a valid academic FreeSurfer `license.txt` and sync/acquire `ds003126 v1.4.0` via `scripts/acquire_ds003126.py --confirm-download`.
3. Run `bids-validator`, `scripts/audit_ds003126_cohort.py`, and inspect actual `*_events.tsv` trial types + `fmap/`/`SliceTiming` sidecars.
4. Execute and visually QC the single-subject `fMRIPrep 24.1.1` pilot (`sub-047EPKL011005`), then complete batch preprocessing with `PortableFMRIPrepBatchRunner`.
5. Implement/enable `nilearn` ROI time-series extraction against verified derivatives, generate real QC reports via `MRIQualityController`, freeze feature tables (`REAL_DS003126_FMRIPREP`), and run pre-registered `5×3` nested CV (`MRIMLExperimentInterface`, `ETDD70` strictly independent).
