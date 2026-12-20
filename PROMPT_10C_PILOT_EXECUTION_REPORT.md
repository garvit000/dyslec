# Prompt 10C Pilot Authorization, Readiness & Execution Report (`sub-047EPKL011005`)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Date:** 2026-12-20 | **Branch:** `main` | **Pre-10C HEAD:** `b52c2d4`  
**Runner:** [run_prompt10c_pilot.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/run_prompt10c_pilot.py) | **Execution Log:** [prompt10c_execution.jsonl](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/MRI_PROCESSING_LOGS/prompt10c_execution.jsonl)

---

## 1. Prompt 10C Verification & Authorization Gate Summary

| Requirement (Prompt 10C Steps 1–13) | Status | Verified Facts & Evidence |
| :--- | :---: | :--- |
| **1. Brainlife CLI & Live Authentication** | **`BLOCKED`** | `bl_cli_path=null` (`npm` available at `C:\Program Files\nodejs\npm.CMD`), `BRAINLIFE_JWT` unset, `~/.config/brainlife.io/.jwt` absent (`AUTHENTICATION_REQUIRED`). |
| **2. Authenticated Account Compute Eligibility, Quota & Permissions** | **`BLOCKED`** | `BrainlifeClient.inspect_account_eligibility()` paused cleanly (`AUTHENTICATION_REQUIRED`): projects, accessible resources, and quotas cannot be verified until `bl login --ttl 7`. |
| **3. Brainlife `app-fmriprep` & Pilot BIDS Configuration** | **`VERIFIED`** | Live app `5c61c69f14027a01b14adcb3` (`fMRIPrep - Volume Output`, `nipreps/fmriprep:24.1.1` on `quartz @ IU`, `slurm147`, `72.13%` service success rate) confirmed; validated payload `{"space": "MNI152NLin2009cAsym", "resolution": "2mm", "skipbidsvalidation": false, "aroma": false}`. |
| **4. Live Pilot BIDS Reconfirmation (`sub-047EPKL011005`)** | **`VERIFIED`** | Live OpenNeuro `ds003126 v1.4.0` (`CC0`) confirmed `sub-047EPKL011005` (`DL`, age `9.0`, `M`): **`11`** expected files, **`68.36 MB`**, trial types `["fixation", "pseudohomophone", "word"]`, `0` fieldmaps, `SliceTiming` absent. |
| **5. Storage & Transfer Headroom** | **`VERIFIED`** | Local disk has **`12.79 GB`** free (`storage_ok=true`, vs `5.0 GB` minimum gate and `68.36 MB` pilot subset). |
| **6. Explicit External Upload & Compute Authorization** | **`BLOCKED`** | Held cleanly at `confirm_external_upload=False` and `confirm_job_submit=False` (plus target `--project-id` required). Per Prompt 10C rule 6, the prompt text alone is never treated as transfer or compute approval. |
| **7–10. Pilot Upload, `fMRIPrep` Submission, Polling & Derivative Retrieval** | **`NOT_EXECUTED`** | **0 participants processed; 0 genuine derivatives generated** ([REAL_MRI_DERIVATIVES_MANIFEST.csv](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/REAL_MRI_DERIVATIVES_MANIFEST.csv) records `derivatives_generated=False`, `status=BLOCKED`). |
| **11–13. Pilot QC (`Mean FD <= 0.5 mm`, Outliers `<= 25%`) & Scale-Up Lock** | **`NOT_EXECUTED`** | Preserved `MRIQCThresholds` defaults untouched (`max_mean_fd_mm=0.5`, `max_fd_outlier_pct=25.0`); **`cohort_scaleup_authorized=False`**. |

---

## 2. Exact Next Steps Required From the User to Authorize & Run the Pilot

1. Install Brainlife CLI and authenticate your academic Brainlife account locally (outside Git):
   ```powershell
   npm install -g brainlife
   bl login --ttl 7
   ```
2. Verify your Brainlife project ID (e.g., `bl project query`) and confirm **both** authorizations explicitly in your reply:
   - Permission to acquire & upload `sub-047EPKL011005` (`11` BIDS files, `68.36 MB`, OpenNeuro `ds003126 v1.4.0` `CC0`) to your Brainlife project.
   - Permission to submit the single-subject `app-fmriprep` (`5c61c69f14027a01b14adcb3`, `aroma=false`) job on your verified free academic Brainlife project.
3. Antigravity will then execute:
   ```powershell
   python scripts/run_prompt10c_pilot.py --project-id <PROJECT_ID> --confirm-external-upload --confirm-job-submit
   ```
