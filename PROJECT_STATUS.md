# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Updated:** 2026-12-16  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Current Phase & Milestone Summary

- **Phase 1 (Scientific Direction):** Complete & committed (`0c75484`).
- **Phase 2 (Repository Audit):** Complete & committed (`82a6e08`).
- **Phase 3A (Revised Architecture & Initial Software Foundation):** Complete & unit-tested (12/12 tests passing).
- **Next Phase (Pending Approval):** Prompt 3 — Dataset Verification and Preparation (verify licences, versions, participant counts, modalities, and derivatives for `ETDD70`, `ds003126`, `Figshare`, and `ds005577`).

---

## 2. Implemented vs. Remaining Components

| Component | Status | Details |
| :--- | :--- | :--- |
| **Legacy `model/` Directory** | **Preserved Untouched** | EEG confusion pipeline & `view_fmri.py` retained as separate legacy baseline |
| **`pyproject.toml` & `environments/`** | **Implemented** | Separate dependency groups (`ml`, `eyetracking`, `neuroimaging`, `dl`, `dev`) + MRI container reference |
| **`configs/` (Base, Datasets, Experiments)** | **Implemented** | 5x3 nested CV, `roc_auc` primary metric, augmentation off by default, provisional dataset manifests |
| **`src/dyslec/config.py` & `logging_utils.py`** | **Implemented & Tested** | Pydantic config validation + structured logging |
| **`src/dyslec/datasets/` (`registry.py`, `validator.py`)** | **Implemented & Tested** | Provisional dataset registry + participant/label/forbidden-feature validation |
| **`src/dyslec/experiments/` (`splits.py`, `tracker.py`)** | **Implemented & Tested** | 5x3 `StratifiedGroupKFold` split manager + run manifest tracker |
| **Dataset Download & Verification (Stage 3)** | **Pending Approval** | Verify actual metadata/licences/derivatives before large downloads |
| **Preprocessing & Feature Extraction (Layers 2–3)** | **Pending Stage 3** | MRI (fMRI/sMRI/dMRI) & eye-tracking (`ETDD70`/Figshare) modules |
| **ML, Optimisation, Evaluation, XAI, Reporting (Layers 4–8)** | **Pending Stage 3** | Model factory, nested-CV runner, controls, SHAP/ROI maps, Tables 1–12 |
