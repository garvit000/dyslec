# System Architecture

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Version:** 0.2.0 (Revised Architecture & Initial Software Foundation)

---

## 1. Architectural Principles & Research Integrity

1. **Neuroimaging as Central Pillar:** Neuroimaging (`ds003126` child fMRI/sMRI, `ds005577` adult sMRI/dMRI/fMRI) is the central pillar; eye-tracking (`ETDD70`, Figshare reading-risk) serves as complementary behavioural screening.
2. **Preservation of Legacy `model/` Directory:** `model/` (`train.py`, `run.py`, `test_model.py`, `view_fmri.py`, `dyslexia_model.h5`) is preserved untouched as a separate legacy EEG confusion-classification experiment, not a clinical dyslexia baseline.
3. **Provisional Dataset Metadata:** All dataset details (participant counts, ages, diagnoses, tasks, acquisition parameters, licences) are marked `provisional_unverified` in `configs/datasets/*.yaml` until verified in Stage 3 against:
   - `ETDD70`: `https://zenodo.org/records/17513247`
   - Child MRI (`ds003126`): `https://openneuro.org/datasets/ds003126/versions/1.4.0`
   - Figshare Reading-Risk: `https://doi.org/10.6084/m9.figshare.c.3521379`
   - Adult MRI (`ds005577`): `https://openneuro.org/datasets/ds005577`
4. **No Artificial Multimodal Fusion:** Disjoint participants across separate datasets are never fused into a synthetic multimodal dataset.
5. **Leakage-Prevention Mechanisms (Not Absolute Claims):** All data-dependent operations (imputation, scaling, clipping, feature selection, augmentation, confound adjustment, calibration, threshold selection, hyperparameter tuning) occur strictly inside training folds, verified by unit tests (`tests/unit/test_splits.py`).

---

## 2. Revised 8-Layer System Architecture

```mermaid
flowchart TB
    CFG["Central YAML Configs (configs/) & Schemas (dyslec.config)"] --> L1

    subgraph L1["Layer 1: Dataset Management (dyslec.datasets)"]
        D1["DatasetRegistry (Provisional -> Verified)"]
        D2["DatasetValidator & Forbidden-Feature Guard"]
        D3["Downloader & Checksum/Version Audit (Stage 3+)"]
    end

    subgraph L2["Layer 2: Preprocessing & QC (dyslec.preprocessing)"]
        P1["Neuroimaging: Inspect Derivatives / fMRIPrep / FreeSurfer-ANTs / QSIPrep-FSL-DIPY"]
        P2["Eye-Tracking: Blink/Artifact QC & Task Alignment"]
        P3["Confound & Motion QC + Participant Grouping"]
    end

    subgraph L3["Layer 3: Feature Extraction (dyslec.features)"]
        F1["fMRI: Task GLM Contrasts & ROI Activation (Connectivity only if justified)"]
        F2["sMRI: Cortical Thickness, Surface Area, Volumes (+ ICV adjustment)"]
        F3["dMRI: Justified Multi-Shell / Tensor FA & MD Modelling"]
        F4["Eye-Tracking: Fixation, Saccade, Regression, Global Groups"]
    end

    subgraph L4["Layer 4: Machine Learning (dyslec.models)"]
        M1["Logistic Regression | SVM | Random Forest | LightGBM | XGBoost"]
    end

    subgraph L5["Layer 5: Experiment Optimisation & Controls (dyslec.experiments)"]
        E1["ParticipantSplitManager (5x3 Nested StratifiedGroupKFold)"]
        E2["Stages A-E: Dummy/Default -> Bounded Tuning (20-30 trials) -> Outer Test"]
        E3["Controls: Permutation Tests, Confounds, Augmentation Ablation (Off by Default)"]
        E4["ExperimentTracker (Manifest Validation, Config Snapshots, All Runs Recorded)"]
    end

    subgraph L6["Layer 6: Evaluation & Uncertainty (dyslec.evaluation)"]
        EV1["Primary: ROC-AUC | Secondary: Acc, Bal-Acc, Prec, Sens, Spec, F1, PR-AUC"]
        EV2["Participant-Level Aggregation, Calibration, CIs, Confusion Matrices"]
    end

    subgraph L7["Layer 7: Explainability (dyslec.explainability)"]
        X1["SHAP, Permutation Importance & Fold Stability"]
        X2["Distinct Task Activation Maps vs. Model ROI Importance"]
    end

    subgraph L8["Layer 8: Research Reporting (dyslec.reporting)"]
        R1["Publication Tables 1-12 (CSV, Markdown, LaTeX)"]
        R2["Cross-Dataset Findings & Limitations (No Unjustified Meta-Analysis)"]
    end

    L1 --> L2 --> L3 --> L4
    L4 <--> L5
    L5 --> L6 --> L7 --> L8
```

---

## 3. End-to-End Data Flow Diagram

```mermaid
flowchart LR
    RAW["Raw Data (data/raw/<dataset>/)"] --> REG["Layer 1: Registry + Version/License/QC Check"]
    REG --> PREP["Layer 2: Modality Preprocessing (Verified Derivatives or Containerised MRI Tools)"]
    PREP --> FEAT["Layer 3: Feature Extraction + Group Tagging -> data/processed/<dataset>/"]
    FEAT --> OUTER["Layer 5: Outer 5-Fold StratifiedGroupKFold (by subject_id)"]

    OUTER -->|Train Fold Only| INNER["Inner 3-Fold StratifiedGroupKFold + In-Fold Pipeline (Impute/Scale/Select/Optional Augment)"]
    INNER -->|Stage A/B/C| FIT["Fit Selected Model on Outer Train Fold"]
    OUTER -->|Untouched Outer Test Participants| EVAL["Layer 6: Out-of-Fold Evaluation (ROC-AUC, Sens, Spec, Calibration, CIs)"]
    FIT --> EVAL
    FIT --> XAI["Layer 7: Held-Out SHAP, Permutation, ROI Maps (Separate from Activation Maps)"]

    EVAL --> TRACK["ExperimentTracker: outputs/<exp>/<dataset>/<run_id>/ (All Runs + Split Manifests)"]
    XAI --> TRACK
    TRACK --> REP["Layer 8: Tables 1-12 (CSV/MD/LaTeX) + Synthesis"]
```

---

## 4. Neuroimaging Preprocessing Standards

- **Functional MRI (`ds003126`, `ds005577`):** Inspect existing preprocessed derivatives first; use `fMRIPrep` where raw preprocessing is required. Include motion correction, registration, confound regression, QC metrics, and task-specific GLM contrasts before ROI-level activation extraction. Functional connectivity is used only when justified by acquisition and task design.
- **Structural MRI:** Use validated morphometric tools (`FreeSurfer` / `ANTs`) or verified derivatives; extract cortical thickness, surface area, and regional volumes with intracranial volume (ICV) adjustment where appropriate.
- **Diffusion MRI (`ds005577`):** Verify diffusion acquisition parameters (`b`-shells, phase-encoding) first; apply `QSIPrep` / `FSL` / `DIPY` motion and distortion correction and justified multi-shell modelling (never fitting conventional DTI tensors indiscriminately to high-$b$-value shells).
- **Reproducible Environment:** `environments/neuroimaging.Dockerfile` and `environments/README.md` document containerised MRI tooling and disk/RAM estimates prior to execution.

---

## 5. Implemented Foundation Files (Stage 1–2)

| File | Status | Responsibility |
| :--- | :--- | :--- |
| `pyproject.toml` | Implemented | Package build + separated dependency groups (`core`, `ml`, `eyetracking`, `neuroimaging`, `dl`, `dev`) |
| `configs/base.yaml` | Implemented | Global defaults: 5x3 nested CV, `roc_auc` primary metric, augmentation disabled by default, 25-trial search budget |
| `configs/datasets/*.yaml` | Implemented | Provisional manifests for `etdd70`, `figshare_risk`, `ds003126`, `ds005577` |
| `configs/experiments/*.yaml` | Implemented | Configs for `baseline_vs_optimised`, `feature_ablation`, `augmentation_ablation`, `control_experiments` |
| `src/dyslec/config.py` | Implemented & Tested | Pydantic schemas + YAML loaders enforcing `in_fold_only=True` |
| `src/dyslec/logging_utils.py` | Implemented | Structured console and file logger |
| `src/dyslec/datasets/registry.py` | Implemented & Tested | Dataset manifest registry and provisional status reporting |
| `src/dyslec/datasets/validator.py` | Implemented & Tested | Participant/label consistency checks and forbidden-feature guard |
| `src/dyslec/experiments/splits.py` | Implemented & Tested | `ParticipantSplitManager` (5x3 `StratifiedGroupKFold`, overlap check, split manifest JSON) |
| `src/dyslec/experiments/tracker.py` | Implemented & Tested | `ExperimentTracker` (config snapshots, git commit, manifest validation, failed/completed recording) |
| `environments/*` | Implemented | Neuroimaging Dockerfile reference and compute/disk requirements |
| `tests/unit/*.py` | Implemented & Passing | 12 unit tests covering configs, registry/validator, nested splits, and tracker |
