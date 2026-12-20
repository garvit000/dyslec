# Real MRI Preprocessing Report (`ds003126` v1.4.0 — Prompts 10–10C)

**Updated:** 2026-12-20 | **Derivatives Ledger:** [REAL_MRI_DERIVATIVES_MANIFEST.csv](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/REAL_MRI_DERIVATIVES_MANIFEST.csv)

---

## 1. Honest Execution Status (Zero Fake Derivatives)

| Pipeline Stage | Status | Exact Explanation |
| :--- | :---: | :--- |
| **Brainlife `app-fmriprep` App & Container Audit (`5c61c69f14027a01b14adcb3`)** | **`VERIFIED`** | Live API + `brainlife/app-fmriprep/master/main` verified: `docker://nipreps/fmriprep:24.1.1` on `quartz @ IU` / `slurm147` (`ppn=16`, `walltime=9h`, `vmem=28gb`, `72.13%` service success rate); legacy FreeSurfer `58c56d92e13a50849b258801` is deprecated by `5fe1056057aacd480f2f8e48` (`Freesurfer 7.1.1`). |
| **Anatomical & Functional Preprocessing (`T1w` + `BOLD` via Brainlife Pilot)** | **`NOT_EXECUTED`** (`BLOCKED`) | Held cleanly at Prompt 10C gate (`MRI_PROCESSING_LOGS/prompt10c_execution.jsonl`): `bl` CLI absent, JWT absent, account eligibility unverified, and explicit `confirm_external_upload` / `confirm_job_submit` flags false. **0 participants processed; 0 derivatives generated.** |

---

## 2. Live Metadata & Brainlife App Calibration (`Prompt 10B` Guardrails)
By inspecting live `ds003126 v1.4.0` CRN metadata (`task-read_bold.json` & BIDS trees) alongside `brainlife/app-fmriprep`:
1. **`aroma=False` Enforced (`build_fmriprep_job_config`):** Upstream `app-fmriprep` invokes `nipreps/fmriprep:24.1.1`, which removed `--use-aroma`; setting `aroma=True` would crash execution and is blocked by `ValueError`.
2. **`SliceTiming` & `fmap/` Calibration:** Root `task-read_bold.json` provides `RepetitionTime = 2.34 s`, `PhaseEncodingDirection = "j-"`, and `TotalReadoutTime = 0.0409508 s`, with **`SliceTiming` absent** and **`has_fmap_directory = False`** (upstream `app-fmriprep` runs `--use-syn-sdc` cleanly without fabricating slice timing or fieldmaps).
3. **Resumable Local/Cloud Dispatch:** `BrainlifeClient` (`src/dyslec/automation/clients.py`), `run_prompt10b_readiness_and_pilot_gate()` (`src/dyslec/preprocessing/prompt10b_mri.py`), and `package_bids_subset_for_nsg()` stand ready without altering raw data or training models.
