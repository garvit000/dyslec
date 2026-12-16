# Project Status

**Repository:** `https://github.com/garvit000/dyslec`  
**Audit Date:** 2026-12-16  
**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*

---

## 1. Executive Summary

The repository currently contains a **working, smoke-tested EEG confusion-classification pipeline** (`model/train.py`, `model/run.py`, `model/test_model.py`) with a pre-trained Keras checkpoint (`model/dyslexia_model.h5`), plus a **standalone fMRI volume viewer** (`model/view_fmri.py`) and **dataset documentation placeholders** for eye-tracking (`ETDD70`) and handwriting (`data.yaml`).

No eye-tracking, fMRI, or handwriting machine learning pipelines are implemented yet. The existing EEG model classifies **adult MOOC cognitive confusion** (`Confused-EEG`), not clinical dyslexia, and exhibits **subject/video identifier leakage** and **row-level split leakage**.

---

## 2. Modality & Component Status Matrix

| Component / Modality | Status | Existing Implementation | Target / Proposed Extension |
| :--- | :--- | :--- | :--- |
| **EEG Pipeline** (`Confused-EEG`) | **Implemented (Baseline with Leakage)** | `model/train.py`, `model/run.py`, `model/test_model.py`, `model/dyslexia_model.h5` | Audit leakage; add participant-independent `GroupKFold` evaluation excluding `SubjectID` & `VideoID` |
| **fMRI (`ds003126`)** | **Visualisation Only** | `model/view_fmri.py` (`nilearn.plotting.plot_epi`) | ROI feature extraction, participant-independent ML classification (dyslexia vs. SpD vs. control), and XAI |
| **Eye-Tracking (`ETDD70`)** | **Documentation Only** | `model/datasets/eye-tracking/README.md` | Feature extraction, feature-group ablation, nested-CV baseline vs. optimised ML, in-fold augmentation, SHAP |
| **Handwriting** | **Config Placeholder Only** | `model/datasets/hand-writing/data.yaml` | Out of primary neuroimaging/eye-tracking scope unless separately prioritised |
| **Datasets (Local Storage)** | **Not Included (Gitignored)** | Tracked via `.gitignore`; must be downloaded externally | Download `ETDD70`, `ds003126`, and `Confused-EEG` locally prior to experiment execution |
| **Scientific Direction Docs** | **Established (Awaiting Approval)** | `RESEARCH_OBJECTIVES.md`, `RESEARCH_GAP.md`, `LITERATURE_REVIEW.md`, `RESEARCH_QUESTIONS.md`, `PROPOSED_CONTRIBUTIONS.md` | — |

---

## 3. Environment & Dependency Readiness

- **Core ML Stack (`model/requirements.txt`):** `tensorflow>=2.19,<3`, `numpy>=2.0,<3`, `pandas>=2.2,<3`, `scikit-learn>=1.5,<2`, `matplotlib>=3.8,<4`, `joblib>=1.4,<2`.
- **Optional / Testing:** `seaborn>=0.13,<1` (notebook), `nilearn>=0.11,<1` and `nibabel>=5.3,<6` (`view_fmri.py`), `pytest>=8.0,<9` (`test_model.py`).
- **Encoding Note:** `model/requirements.txt` is currently saved in UTF-16LE encoding (580 bytes).
- **Missing Dependencies for Proposed Work:** `xgboost`, `shap`, `imbalanced-learn` (for strictly in-fold SMOTE), and `pymovements` (optional for raw `ETDD70` gaze processing) are not yet listed in `model/requirements.txt`.

---

## 4. Clear Separation: Existing vs. Proposed Functionality

- **Existing (Do Not Break):**
  - `model/train.py` & `model/run.py` CLI and Keras compatibility shims (`CustomDense`, `CustomBatchNormalization`).
  - `model/test_model.py` smoke tests.
  - `model/view_fmri.py` standalone EPI viewer.
- **Proposed (Pending Approval):**
  - Zero-leakage EEG audit mode (subject-grouped CV, no `SubjectID`/`VideoID`).
  - Complete `ETDD70` eye-tracking benchmark, feature-group ablation, nested-CV tuning, in-fold augmentation ablation, and SHAP stability analysis.
  - Complete `ds003126` fMRI ROI classification and neuroanatomical interpretation pipeline.
  - Cross-dataset scientific synthesis comparing child vs. adult findings and early-detection limitations.
