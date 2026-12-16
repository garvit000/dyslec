# Existing Architecture

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Repository File Inventory & Component Breakdown

### 1.1 `model/train.py` (169 lines)
- **Purpose:** End-to-end training script for the EEG confusion classifier, replacing the Kaggle notebook environment with a local script.
- **Inputs:**
  - `model/datasets/eeg/EEG_data.csv`
  - `model/datasets/eeg/demographic_info.csv`
- **Processing:**
  1. Inner-merges EEG and demographic CSVs on `SubjectID` after stripping leading spaces from demographic column headers (`' subject ID'`, `' gender'`, `' age'`, `' ethnicity'`).
  2. Encodes `gender` (`M`→1, `F`→0) and `ethnicity` (`Han Chinese`→0, `Bengali`→1, `English`→2).
  3. Runs `mutual_info_classif` across all columns against `user-definedlabeln` (before splitting), then selects a hardcoded 14-feature list (`top_fea`).
  4. Splits data via two sequential `train_test_split(..., random_state=108, test_size=0.27)` calls (~53.3% train, ~19.7% val, 27.0% test).
  5. Fits `StandardScaler` on `xtr` only and transforms `xtr`, `xval`, `xte`.
  6. Builds and trains a 9-layer Keras MLP (`EarlyStopping(patience=20, min_delta=0.0001, restore_best_weights=True)`, `batch_size=28`, `epochs=150`).
- **Outputs:**
  - `model/dyslexia_model.h5` (trained Keras model, tracked in git)
  - `model/scaler.joblib` (fitted `StandardScaler`, gitignored)
  - `model/features.json` (ordered list of 14 feature names, gitignored)
  - `model/plots/loss.png` and `model/plots/accuracy.png` (gitignored)
- **Libraries:** `os`, `json`, `sys`, `numpy`, `pandas`, `matplotlib` (`Agg` backend), `joblib`, `scikit-learn` (`mutual_info_classif`, `StandardScaler`, `train_test_split`), `tensorflow.keras`.
- **Limitations:** Includes `SubjectID` and `VideoID` as features; uses row-level random splits instead of participant-grouped splits; computes mutual information on the full dataset; trains on adult confusion labels rather than dyslexia labels.

---

### 1.2 `model/run.py` (200 lines)
- **Purpose:** CLI inference script for scoring a random dataset row, a specific `--sample N`, or 14 raw `--features V1 ... V14`.
- **Inputs:** `model/dyslexia_model.h5`, optional `model/scaler.joblib`, optional `model/features.json`, and optional `EEG_data.csv` + `demographic_info.csv` (not required when `--features` is passed).
- **Processing:**
  1. Loads `features.json` (or falls back to `DEFAULT_FEATURES`).
  2. Loads `dyslexia_model.h5` with `CustomDense` (strips `quantization_config`) and `CustomBatchNormalization` (strips `renorm*` arguments) for cross-version Keras compatibility.
  3. Loads `scaler.joblib` (or falls back to fitting `StandardScaler` on the full dataset if `scaler.joblib` is missing).
  4. Scales the 14-feature input as a named `DataFrame` and runs `model.predict(..., verbose=0)`.
- **Outputs:** Console printout of input values, raw 2-element sigmoid vector, `argmax` predicted class, and accuracy comparison if `actual_label` is available.
- **Libraries:** `argparse`, `json`, `os`, `sys`, `warnings`, `numpy`, `pandas`, `joblib`, `tensorflow`, `sklearn.preprocessing.StandardScaler`.
- **Limitations:** Fallback scaler refits on the full dataset; `argmax` is applied to two independent `sigmoid` outputs trained with `binary_crossentropy` rather than `softmax` or single-logit binary output.

---

### 1.3 `model/test_model.py` (71 lines)
- **Purpose:** Pytest smoke-test suite verifying model/feature alignment and inference behaviour.
- **Inputs:** `run.py` module, `dyslexia_model.h5`, `features.json`, and EEG dataset CSVs (skips automatically if model or dataset is absent).
- **Processing:**
  1. `test_features_match_model_input`: verifies 14 features match `model.input_shape[-1]`.
  2. `test_saved_features_match_default`: verifies `features.json == run.DEFAULT_FEATURES`.
  3. `test_inference_returns_probabilities`: verifies output shape `(2,)` in `[0, 1]`.
  4. `test_inference_is_deterministic`: verifies identical predictions on repeated calls.
- **Outputs:** Pass/skip/fail test status via `pytest`.
- **Libraries:** `json`, `os`, `numpy`, `pytest`, `run`.
- **Limitations:** Smoke tests only; does not test training, data leakage, or subject-independent generalisation.

---

### 1.4 `model/eeg-analysis-of-confusion-for-dyslexia-diagnosis.py` & `.ipynb` (334 lines)
- **Purpose:** Original exploratory Kaggle notebook (course project for `BIO F242: Introduction to BioInformatics`) and its `.py` export.
- **Inputs:** `/kaggle/input/confused-eeg/EEG_data.csv` and `demographic_info.csv`.
- **Processing:** Exploratory EDA (`seaborn` distribution and scatter plots), `mutual_info_classif`, full-dataset `StandardScaler().fit_transform(df[top_fea])` **before** `train_test_split`, and the 9-layer Keras MLP.
- **Outputs:** Inline plots and test evaluation metrics.
- **Libraries:** `numpy`, `pandas`, `matplotlib`, `seaborn`, `scikit-learn`, `tensorflow.keras`.
- **Limitations:** Contains Kaggle-specific paths (`/kaggle/input`), `get_ipython()` magic, and full-dataset scaling prior to splitting (fixed in `train.py`).

---

### 1.5 `model/view_fmri.py` (49 lines)
- **Purpose:** Standalone CLI viewer for inspecting a single 3D/4D `.nii.gz` fMRI BOLD scan.
- **Inputs:** Path to a `.nii.gz` volume (referencing OpenNeuro `ds003126`) and optional `--save OUT`.
- **Processing:** Calls `nilearn.plotting.plot_epi(args.scan, title=...)` and either saves via `matplotlib` or opens an interactive window.
- **Outputs:** On-screen plot or saved image file.
- **Libraries:** `argparse`, `os`, `sys`, `matplotlib.pyplot`, `nilearn.plotting`.
- **Limitations:** Purely visual; performs **no** fMRI preprocessing, GLM/beta extraction, ROI parcellation, or ML classification.

---

### 1.6 Supporting Files & Dataset Documentation
- **`README.md` (76 lines):** Documents project overview, dataset download links, setup/inference/training/test instructions, and explicitly warns about `SubjectID`/`VideoID` leakage.
- **`model/requirements.txt` (580 bytes, UTF-16LE):** Pins core, notebook, optional fMRI, and test dependencies.
- **`.gitignore` (29 lines):** Ignores `model/datasets/**` (keeping `README.md` and `*.yaml`), `model/plots/`, `model/scaler.joblib`, and `model/features.json`, while tracking `model/dyslexia_model.h5`.
- **`model/datasets/eye-tracking/README.md` (53 lines):** Documents `ETDD70` (70 Czech children, 250 Hz, 3 tasks, Zenodo DOI `10.5281/zenodo.13332134`, Sedmidubský et al. 2024).
- **`model/datasets/hand-writing/data.yaml` (4 lines):** YOLO dataset config with 3 classes (`['Normal', 'Reversal', 'Corrected']`) pointing to `/kaggle/working/synthdata/images/{train,val}`.

---

## 2. Existing Neural Network Architecture (`model/train.py`)

- **Input:** 14 standardised features (`VideoID`, `Attention`, `Alpha2`, `Delta`, `Gamma1`, `Theta`, `Beta1`, `Alpha1`, `Mediation`, `Gamma2`, `SubjectID`, `Beta2`, `Raw`, `age`).
- **Hidden Layers (8 Dense blocks, each `Dense(relu) -> BatchNormalization -> Dropout`):**
  1. `Dense(64)` + `BN` + `Dropout(0.27)`
  2. `Dense(124)` + `BN` + `Dropout(0.30)`
  3. `Dense(248)` + `BN` + `Dropout(0.32)`
  4. `Dense(512)` + `BN` + `Dropout(0.27)`
  5. `Dense(664)` + `BN` + `Dropout(0.30)`
  6. `Dense(512)` + `BN` + `Dropout(0.32)`
  7. `Dense(264)` + `BN` + `Dropout(0.27)`
  8. `Dense(124)` + `BN` + `Dropout(0.30)`
- **Output Layer:** `Dense(2, activation='sigmoid')`
- **Compilation & Training:** `adamax`, `binary_crossentropy`, `accuracy`, `batch_size=28`, `epochs=150`, `EarlyStopping(patience=20, min_delta=0.0001, restore_best_weights=True)`.
- **Saved Artifact:** `model/dyslexia_model.h5` (12,434,336 bytes).

---

## 3. Reusable vs. Missing Functionality

- **Reusable:**
  - `run.py` Keras custom-layer compatibility wrappers (`CustomDense`, `CustomBatchNormalization`).
  - `train.py` in-split `StandardScaler` persistence (`scaler.joblib`) and `features.json` schema pattern.
  - `view_fmri.py` CLI structure and `nilearn` integration as a starting point for `ds003126` neuroimaging scripts.
- **Missing:**
  - Participant-grouped cross-validation (`GroupKFold` / LOSO) and zero-leakage feature selection.
  - Any `ETDD70` eye-tracking data loader, feature-group parser, or ML/XAI pipeline.
  - Any `ds003126` fMRI preprocessing, ROI extraction, or classification pipeline.
  - Traditional ML baselines (Logistic Regression, SVM, Random Forest, XGBoost), nested-CV tuning, in-fold data augmentation, and SHAP/permutation interpretability.
