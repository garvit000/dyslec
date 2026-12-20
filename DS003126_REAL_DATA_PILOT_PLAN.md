# ds003126 Real-Data Pilot Plan (Revised Prompt 9C)

**Notebook:** [DS003126_Kaggle_Real_Data_Pilot.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Kaggle_Real_Data_Pilot.ipynb) (`IMPLEMENTED_NOT_VALIDATED_ON_REAL_MRI`)  
**Target Pilot Participant:** `sub-047EPKL011005` (`select_pilot_participant` with deterministic fallback)

---

## 1. Gated Execution Sequence
1. **Runtime & Storage Preflight:** Run `Kaggle_Runtime_Diagnostics.ipynb` (`cpu_count`, `ram_total_gb`, `/kaggle/tmp`, `/kaggle/working`, `container_gate`).
2. **Confirmed OpenNeuro Acquisition (`CONFIRM_OPENNEURO_DOWNLOAD = False`):**
   - Inspect live OpenNeuro snapshot `ds003126 v1.4.0` (`~3.84 GB` historical) via `inspect_ds003126_snapshot("1.4.0")`.
   - Download into ephemeral `/kaggle/tmp/dyslec/raw/ds003126` via `scripts/acquire_ds003126.py` **only** after researcher sets `CONFIRM_OPENNEURO_DOWNLOAD = True` and `verify_openneuro_confirmation_gate` passes.
3. **Integrity, Eligibility & Missing-Runs Revalidation:**
   - Verify SHA-256 digests (`verify_ds003126_checksums`), BIDS structure, and recalculate `58` participants / `TD`/`DL`/`SpD` counts + `6` missing-events BOLD runs (`audit_ds003126_cohort.py` + `audit_ds003126_missing_events_and_metadata`), saving manifests to persistent `/kaggle/working/dyslec/manifests/`.
4. **Container & FreeSurfer Licence Gate (`CONFIRM_REAL_PILOT = False`):**
   - Check live `check_container_runtime_feasibility("24.1.1")` and private `license.txt`. If `BLOCKED` inside Kaggle, **stop cleanly** before pilot preprocessing and preserve the verified eligibility/BIDS manifests in `/kaggle/working`.
5. **Single-Participant Validation (Only if Container & License Ready):**
   - Process `sub-047EPKL011005` alone (`run_batch([subject_id], dry_run=False)`), validate HTML report + T1w/BOLD MNI NIfTIs + `confounds_timeseries.tsv` (`validate_fmriprep_pilot_outputs`), and measure actual runtime/RAM/scratch to calibrate batch size before cohort runs.
