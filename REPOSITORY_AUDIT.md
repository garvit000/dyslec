# Repository Audit

**Repository:** `https://github.com/garvit000/dyslec`  
**Audit Scope:** Complete read-only inspection of all source files, configs, saved artifacts, and documentation prior to extending the codebase.

---

## 1. Critical Methodological & Data-Leakage Findings

### 1.1 Participant & Stimulus Identifiers Used as Features (`CRITICAL`)
- **Location:** `model/train.py` (lines 85–86) and `model/run.py` (lines 40–42).
- **Finding:** Both `SubjectID` and `VideoID` are included among the 14 input features (`top_fea`) passed to the neural network.
- **Impact:** These are administrative identifiers, not physiological EEG measurements. The model can memorise subject-specific baselines and video-specific label distributions, inflating held-out test accuracy (~94.5% noted in `README.md`) while failing to generalise to unseen participants or unseen stimuli.

### 1.2 Incorrect Validation Strategy: Row-Level Random Splitting (`CRITICAL`)
- **Location:** `model/train.py` (lines 90–91) and `model/eeg-analysis-of-confusion-for-dyslexia-diagnosis.py` (lines 250–251).
- **Finding:** The dataset is split using two random `train_test_split(..., random_state=108, test_size=0.27)` calls at the individual row level.
- **Impact:** In `Confused-EEG`, each participant contributes many sequential 1-second EEG rows across multiple videos. Random row-level splitting places temporally adjacent rows from the *same* participant and *same* video into training, validation, and test sets simultaneously. A valid evaluation requires participant-independent splitting (`GroupKFold` or Leave-One-Subject-Out grouped by `SubjectID`).

### 1.3 Feature Selection Leakage (`MODERATE`)
- **Location:** `model/train.py` (lines 79–86).
- **Finding:** `mutual_info_classif` is computed across the **entire dataset** (prior to splitting), and the resulting `top_fea` list is hardcoded.
- **Impact:** Test-set label information influences feature ranking, violating strict train/test isolation. Feature selection must be executed *inside* each cross-validation training fold.

### 1.4 Scaling Leakage in Exploratory Notebook & Inference Fallback (`LOW–MODERATE`)
- **Location:** `model/eeg-analysis-of-confusion-for-dyslexia-diagnosis.py` (line 228) and `model/run.py` (line 89).
- **Finding:** `train.py` correctly fits `StandardScaler` on `xtr` only (fixed in commit `b74856e`). However, the exploratory notebook fits `StandardScaler` on the full dataset before splitting, and `run.py`'s fallback path (`load_scaler`) fits `StandardScaler` on the full dataset if `scaler.joblib` is missing.

### 1.5 Target Label Validity: Confusion vs. Clinical Dyslexia (`CRITICAL`)
- **Location:** `model/train.py`, `model/run.py`, `README.md`, and `model/eeg-analysis-of-confusion-for-dyslexia-diagnosis.py` (lines 35–41, 330–334).
- **Finding:** The `Confused-EEG` dataset (`wanghaohan/confused-eeg`, Wang et al., 2013) records single-channel NeuroSky EEG from **adult MOOC students** watching online lecture clips, labelled for **cognitive confusion** (`user-definedlabeln`: 0 = not confused, 1 = confused).
- **Impact:** **These labels do NOT represent developmental dyslexia.** Treating cognitive confusion in adults as a proxy for pediatric dyslexia is clinically invalid; this pipeline should be framed strictly as a cognitive-state EEG baseline / leakage-audit case study rather than a dyslexia diagnostic model.

### 1.6 fMRI Code Scope: Visualisation Only (`INFO`)
- **Location:** `model/view_fmri.py` (lines 1–49).
- **Finding:** `view_fmri.py` loads a single `.nii.gz` volume and plots an EPI slice via `nilearn.plotting.plot_epi`.
- **Impact:** It performs **no** classification, feature extraction, statistical modelling, or group comparison on `ds003126`.

---

## 2. Minor Technical & Engineering Findings

1. **Output Layer / Loss Mismatch (`model/train.py` lines 79, 124–126):** One-hot encodes a binary label into 2 columns (`pd.get_dummies`) and uses `Dense(2, activation='sigmoid')` with `binary_crossentropy`, then uses `np.argmax` in `run.py`. Standard binary classification should use a single output unit (`Dense(1, activation='sigmoid')`) or `Dense(2, activation='softmax')` with `categorical_crossentropy`.
2. **File Encoding (`model/requirements.txt`):** Stored as UTF-16LE (580 bytes), which can cause issues with some tooling or text readers expecting UTF-8.
3. **Model Capacity vs. Tabular Input (`model/train.py`):** A 9-layer MLP (~1.2M+ parameters based on layer widths up to 664, `dyslexia_model.h5` = 12.4 MB) on 14 tabular features is heavily over-parameterised relative to classical tabular baselines (Logistic Regression, SVM, Random Forest, XGBoost).

---

## 3. Summary of Reusable Assets vs. Required Additions

| Category | Reusable as-is | Needs Refactoring / Extension |
| :--- | :--- | :--- |
| **EEG Pipeline** | `run.py` Keras custom-layer loaders; `train.py` `scaler.joblib` pattern | Add leak-free `GroupKFold` mode dropping `SubjectID`/`VideoID` and performing in-fold MI selection |
| **fMRI (`ds003126`)** | `view_fmri.py` `nilearn` CLI pattern | Build ROI extraction, group classification (dyslexia vs. SpD vs. control), and ROI XAI |
| **Eye-Tracking (`ETDD70`)** | `model/datasets/eye-tracking/README.md` | Build full data loader, feature-group ablation, nested-CV models, in-fold augmentation, and SHAP |
| **Testing** | `model/test_model.py` smoke-test structure | Add unit tests for participant-level split integrity (zero subject overlap across folds) |
