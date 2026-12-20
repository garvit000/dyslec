# Next Execution Plan — Antigravity-Driven Automated Sequence (Prompt 9E → Prompt 10)

**Controller Entrypoint:** [scripts/antigravity_controller.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/scripts/antigravity_controller.py)

---

## 1. Automated Execution Sequence Once Minimal User Authorizations Are Provided

1. **Step 1 — GitHub Remote Sync (User Approves Once):**
   - Antigravity runs `python scripts/antigravity_controller.py push-github --confirm-push` so GitHub (`origin/main`) receives all commits for Kaggle/remote workers.
2. **Step 2 — Credential Configuration (No Secrets in Repo):**
   - User configures local environment credentials (never committed to Git):
     - Kaggle API: `~/.kaggle/kaggle.json` (or `KAGGLE_USERNAME` + `KAGGLE_KEY`) on a phone-verified Kaggle account.
     - NSG-R (for heavy Singularity `FreeSurfer` / HPC preprocessing): `NSG_USERNAME`, `NSG_PASSWORD`, `NSG_APP_KEY`, plus private academic FreeSurfer `license.txt`.
3. **Step 3 — Automated Antigravity → Kaggle Diagnostics & OpenNeuro BIDS Audit (`IMPLEMENTED_NOT_EXECUTED`):**
   - `AntigravityExecutionController.submit_kaggle_kernel_job(...)` pushes `Kaggle_Runtime_Diagnostics.ipynb` and `DS003126_Kaggle_Real_Data_Pilot.ipynb` (set with gated OpenNeuro acquisition to `/kaggle/tmp`), polls status automatically, downloads compact BIDS/eligibility/checksum manifests (`<= 10 MB`), and runs `verify_saved_checksums()`.
4. **Step 4 — Automated Antigravity → NSG-R Preprocessing Pilot & Batch (`IMPLEMENTED_NOT_EXECUTED`):**
   - `AntigravityExecutionController.submit_nsg_job(...)` submits BIDS zip packages (`sub-047EPKL011005` single-subject pilot first) to NSG-R, polls respecting `minPollIntervalSeconds`, retrieves validated FreeSurfer `stats/` + derivatives via `.part` atomic download + SHA-256 verification, and resumes interrupted batches via `list_resumable_jobs()`.
5. **Step 5 — Downstream Extraction, QC & Nested-CV MRI Evaluation (`FUTURE_RESEARCH_WORK`):**
   - Run `extract_masked_roi_timeseries()` + `StructuralMRIFeatureExtractor` + `TaskFMRIFeatureExtractor` + `MRIQualityController` on real verified derivatives, freeze `REAL_DS003126_FMRIPREP` feature tables, and execute `5×3` participant-grouped nested CV (`MRIMLExperimentInterface`) strictly independent of frozen `ETDD70`.
