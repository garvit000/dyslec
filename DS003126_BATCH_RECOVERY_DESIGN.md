# ds003126 Resumable Batch & Session Recovery Design (Revised Prompt 9C)

**Module:** `ResumableCohortBatchManager` in [kaggle_mri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/src/dyslec/preprocessing/kaggle_mri.py) (`IMPLEMENTED_AND_TESTED_LOCALLY`)  
**Notebook:** [DS003126_Kaggle_Batch_Processing.ipynb](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/notebooks/mri/DS003126_Kaggle_Batch_Processing.ipynb)

---

## 1. Session Timeout & Interruption Recovery Guarantees
- **Checkpoint Manifest (`batch_recovery_state.json`):** Stores per-subject `status` (`pending`, `running`, `completed`, `failed`, `ineligible_excluded`), `runs_valid`, `runs_excluded`, `attempts`, `started_utc`, `finished_utc`, and `error`.
- **Integrity Verification Before Resume (`verify_completed_integrity`):** Every restart re-verifies `verify_fmriprep_subject_outputs` (`sub-<id>.html` + `sub-<id>/` directory). If files are missing/corrupt from an abrupt `12h` session cutoff, the subject is automatically downgraded back to `pending`.
- **No Overwrite of Valid Outputs:** Verified `completed` subjects return `skipped_verified_completed` without invoking the worker or mutating existing derivatives.
- **Chunked `BATCH_SIZE` & Storage Guard:** Processes `BATCH_SIZE` subjects per session after `assess_kaggle_storage_budget` verifies `/kaggle/tmp` scratch and `/kaggle/working <= 20 GB` output capacity. Tested in [test_kaggle_mri_pipeline.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/tests/unit/test_kaggle_mri_pipeline.py).
