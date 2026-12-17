# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-18  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Independent Execution Tracks (Roadmap)

- **Track A (`ETDD70` Complementary Child Eye-Tracking):** **READY FOR FEATURE EXTRACTION.** Preprocessed (`70/70` eligible, `12` Parquet files, `125.35 MB`), audited for zero-encoded blinks (`< 8%` max per subject), plan documented in `ETDD70_FEATURE_EXTRACTION_PLAN.md`. Can proceed independently (locally or on Colab).
- **Track B (`ds003126` Primary Child Neuroimaging):** **PORTABLE RUNNERS READY; AWAITING HPC/CLOUD ENV.** Local `fMRIPrep` is not approved (`15.70 GB` RAM, `51.53 GB` free, no Docker/Linux distro). Portable Docker/Apptainer pilot (`sub-047EPKL011005`) and resumable batch scripts are ready (`HPC_EXECUTION_GUIDE.md`, `CLOUD_EXECUTION_GUIDE.md`). Primary cohorts: `41` task-fMRI (`22 TD`, `19 DL`), `42` sMRI (`22 TD`, `20 DL`), `16` exploratory `SpD`.
- **Track C (`taran_2024` Resting-State Connectivity):** **BLOCKED_PENDING_PERMISSION.** Retained in architecture with guarded stub; awaiting author permission clarification.

*(Separate modality-specific experiments are never misrepresented as participant-level multimodal fusion; neuroimaging remains the primary research contribution.)*
