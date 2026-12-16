# System Architecture (Revised for 3 Finalised Datasets)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Version:** 0.3.0 (Revised Prompt 2 Audit)

---

## 1. Finalised Research Datasets (3 Independent Experiments)

1. **Primary Neuroimaging — OpenNeuro `ds003126` v1.4.0** (`https://openneuro.org/datasets/ds003126/versions/1.4.0`)
   - Child task-fMRI (`task-read`) + T1w structural MRI; 58 children (22 TD, 16 SpD, 20 dyslexia); **3.84 GB**; CC0; no `derivatives/` (Stage 3 verification reused).
2. **Secondary Neuroimaging — Taran et al. (2024)** (`https://github.com/yastrip/ml-dyslexia-cortex`)
   - Resting-state fMRI functional connectivity features across 7 cortical/attention networks (`AUDITORY`, `CO`, `DAN`, `FP`, `SSM_hand`, `VAN`, `VISUAL`) + between-network archives; **~37.6 MB** (38,495 KB in GitHub API); license unspecified in GitHub API (pending `README.md` / participant count verification).
3. **Complementary Behavioural Screening — `ETDD70`** (`https://zenodo.org/records/17513247`)
   - Child eye-tracking (250 Hz, 3 reading tasks); 70 Czech children (35 dyslexic, 35 non-dyslexic); **148.69 MB**; CC-BY-4.0 (Stage 3 verification reused).
4. **Preserved Legacy Baseline — `model/`**
   - `model/train.py`, `model/run.py`, `model/test_model.py`, `model/view_fmri.py`, `model/dyslexia_model.h5` (`Confused-EEG` adult cognitive confusion classifier). Preserved separately and never mixed into dyslexia benchmarks.

---

## 2. Independent 8-Layer Pipeline Architecture

Each of the three datasets runs through **independent** preprocessing, feature extraction, 5×3 nested `StratifiedGroupKFold` training, evaluation (`roc_auc` primary), and explainability (SHAP / permutation / ROI-network maps) without ever fusing disjoint participants.

```text
dyslec/
├── configs/
│   ├── base.yaml
│   ├── datasets/
│   │   ├── ds003126.yaml         # [Exists - Verified] Child task-fMRI + T1w sMRI
│   │   ├── taran_2024.yaml       # [Modify/Add] Resting-state fMRI connectivity (Taran et al., 2024)
│   │   └── etdd70.yaml           # [Exists - Verified] Child eye-tracking
│   └── experiments/              # [Exists] baseline_vs_optimised, feature_ablation, augmentation_ablation, control_experiments
├── src/dyslec/
│   ├── config.py                 # [Exists]
│   ├── logging_utils.py          # [Exists]
│   ├── datasets/                 # [Exists, extend downloader/validator for taran_2024]
│   ├── preprocessing/            # [To Implement] ds003126 BIDS/fMRIPrep, taran_2024 network parser, etdd70 cleaner
│   ├── features/                 # [To Implement] ds003126 GLM/sMRI ROIs, taran_2024 within/between networks, etdd70 groups
│   ├── models/                   # [To Implement] LR, SVM, RF, LightGBM, XGBoost factory
│   ├── experiments/              # [Exists: splits.py, tracker.py] + [To Implement: runner.py, augmentation.py, controls.py]
│   ├── evaluation/               # [To Implement] metrics.py, calibration.py, uncertainty.py
│   ├── explainability/           # [To Implement] tabular_xai.py, neuro_xai.py
│   └── reporting/                # [To Implement] Tables 1-12 (CSV/MD/LaTeX), figures.py, synthesis.py
├── tests/unit/                   # [Exists: 17 tests] + [To Extend for Layers 2-8]
└── model/                        # [Preserved Untouched] Legacy EEG & view_fmri.py
```

---

## 3. Required Modifications from Previous Foundation

- **Dataset Configs & Registry:** Replace `ds005577.yaml` and `figshare_risk.yaml` with `taran_2024.yaml` (and update `test_config.py` / `test_registry_and_validator.py` assertions accordingly).
- **Downloader & Validator:** Add `git clone` / GitHub archive download plan and `.txt`/`.zip`/`.sav` resting-state connectivity schema validation for `taran_2024`.
- **Reused Stage 3 Work:** All Zenodo (`etdd70`) and OpenNeuro (`ds003126` v1.4.0) metadata verifications, `ParticipantSplitManager` (5×3 nested CV), `ExperimentTracker`, `ParticipantManifestRecord`, and `environments/neuroimaging.Dockerfile` are reused directly without repetition.
