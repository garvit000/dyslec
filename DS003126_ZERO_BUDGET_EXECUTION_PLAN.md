# ds003126 Zero-Budget End-to-End Cloud Execution Plan (Revised Prompt 9C)

**Research Title:** *Advancing Early Detection of Dyslexia by Leveraging AI and Neuroimaging for Enhanced Diagnosis*  
**Strict Cost Constraint:** **$0** (no paid VMs, no paid GPUs, no mandatory Google Drive)

---

## 1. Coordinated Zero-Budget Platform Roles

1. **GitHub (`garvit000/dyslec`):** Stores all version-controlled Python packages (`src/dyslec/`), YAML configs (`configs/environments/kaggle.yaml`), 4 modular Kaggle notebooks, synthetic unit tests (`SYNTHETIC_TEST_ONLY`), and documentation.
2. **Kaggle Notebooks (Primary Hub for Audit, Features & ML):**
   - **Stage A (`Kaggle_Runtime_Diagnostics.ipynb`):** Verifies live Kaggle RAM (`~29–30 GB`), CPUs (`4`), `/kaggle/tmp` vs. `/kaggle/working` (`20 GB` cap), phone-verified internet, and container status.
   - **Stage B (`DS003126_Kaggle_Real_Data_Pilot.ipynb`):** Downloads `ds003126 v1.4.0` (`~3.84 GB`) directly from OpenNeuro into `/kaggle/tmp`, validates SHA-256 + BIDS + `58` participants / `6` missing-events runs, and exports persistent audit manifests (`<= 10 MB`) to `/kaggle/working`.
3. **Neuroscience Gateway (`nsgportal.org`) or Academic Apptainer HPC (Zero-Budget Heavy Preprocessing Engine):**
   - Runs Singularity-backed **`FreeSurfer`** (`FREESURF_EXPANSE`) / containerized **`fMRIPrep 24.1.1`** with a registered free academic FreeSurfer `license.txt` (because nested Docker/Apptainer is blocked inside Kaggle and Colab Free).
   - Validated compact derivatives (FreeSurfer `stats/` + preprocessed MNI BOLD + `confounds_timeseries.tsv`) transfer to a private Kaggle Dataset input (`<= 20 GB` / chunked via `ResumableCohortBatchManager`).
4. **Kaggle (`DS003126_Kaggle_Feature_Extraction.ipynb`):**
   - Enforces `REAL_DS003126_FMRIPREP` provenance (rejecting `SYNTHETIC_TEST_ONLY`), runs `MRIQualityController`, extracts participant-level sMRI + task-fMRI tables, and executes independent `5×3` participant-grouped nested CV via `MRIMLExperimentInterface` (after QC approval; `ETDD70` frozen and never merged).
