# Real MRI Quality-Control Report (`ds003126` v1.4.0 — Prompts 10–10C)

**Updated:** 2026-12-20 | **QC Module:** `MRIQualityController` (`src/dyslec/preprocessing/mri_qc.py`) | **Prompt 10C Log:** `MRI_PROCESSING_LOGS/prompt10c_execution.jsonl`

---

## 1. Prespecified Quantitative & Visual QC Criteria (Defined Prior to Derivative Inspection)
1. **BIDS & Structural Eligibility:** Valid T1w (`shape=(176,224,224)`), finite non-singular affine, FreeSurfer Euler/visual pial-white surface pass (`0.5–6.0 mm` cortical thickness & `0.7–2.6e6 mm^3` eTIV corruption sanity bounds).
2. **Task-fMRI Run Validity:** Verified matching `*_events.tsv` with valid `trial_type` (`fixation`, `pseudohomophone`, `word`), `mean FD <= 0.5 mm`, and FD > `0.5 mm` outlier volumes `<= 25.0%` (`configs/preprocessing/ds003126.yaml`), plus non-empty brain-mask overlap across targeted ROIs.

---

## 2. Live Stage 2 Metadata QC Findings (Verified Directly on OpenNeuro `v1.4.0`)
- **`58 / 58` T1w structural scans** present across all participants (`22 TD`, `20 DL`, `16 SpD`).
- **`6 / 174` BOLD runs** verified lacking `*_events.tsv` on live OpenNeuro CRN (all 6 in the **`DL`** group):
  - `sub-047EPKL011041` (`ses-2 run-01`, `21.5 MB` — retains 2 valid runs)
  - `sub-047EPKL011049` (`ses-2 run-02`, `21.6 MB` — retains 2 valid runs)
  - `sub-047EPKL012017` (`ses-2 run-02`, `20.3 MB` — retains 2 valid runs)
  - `sub-047EPKL012071` (`ses-2 run-01`, `run-02`, `run-03` — `0/3` event runs -> **retained for `sMRI N=42`, excluded from `task-fMRI N=41`**)
- **Derivative Visual/Motion QC Status (`Prompts 10–10C`):** **`NOT_EXECUTED`** (`BLOCKED` awaiting Brainlife CLI/auth + explicit pilot upload/job approvals) — zero preprocessed derivatives exist yet, so zero `mean FD`, `DVARS`, or registration pass/fail values are reported. Prespecified gates (`mean FD <= 0.5 mm`, outliers `<= 25.0%`) remain unchanged.
