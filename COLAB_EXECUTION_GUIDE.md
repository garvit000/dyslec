# Google Colab Execution Guide (Track A & Post-Derivative ML)

**Notebook Wrapper:** `notebooks/dyslec_colab_runner.ipynb`  
**Helper & Config:** `scripts/colab_setup.py`, `configs/environments/colab.yaml`

---

## 1. Scope & Suitability

- **Appropriate Workloads:** Eye-tracking (`ETDD70`) feature extraction, tabular ML training (Logistic Regression, SVM, Random Forest, LightGBM, XGBoost), 5×3 nested-CV hyperparameter optimisation, and SHAP explainability.
- **GPU Note:** Traditional tabular ML and `ETDD70` feature extraction run efficiently on CPU; GPU acceleration is **not** necessary.
- **Inappropriate Workload:** Full raw `fMRIPrep` + `FreeSurfer` MRI preprocessing (`ds003126`) is **not** recommended on standard Colab due to session timeouts, ephemeral local disk, and ~15 GB container size.
- **Data-Use Guard:** Do **not** upload participant-level datasets to Google Drive/Colab without checking dataset licences (`ETDD70`: CC-BY-4.0; `ds003126`: CC0; `taran_2024`: BLOCKED) and obtaining explicit user approval.

## 2. Reproducible Pattern

All core logic remains in `src/dyslec/`. The Colab notebook installs the package (`pip install -e ".[ml]"`), loads `configs/environments/colab.yaml`, verifies identical `random_seed=42` and `5×3 StratifiedGroupKFold` settings via `verify_colab_environment()`, and saves checkpoints/outputs to Drive.
