# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary

- `81759a2` – `b74856e`: Legacy EEG confusion-classification pipeline and `view_fmri.py`.
- `0c75484` – `ca700d0`: Scientific direction, repository audit, 8-layer architecture, 3-dataset alignment.
- `1aee730` & `19beb3b`: Prompt 3 dataset verification, licence audit, and MRI readiness.
- `371483c` & `555b8dd`: Prompt 4 acquisition and raw validation of `ETDD70` and `ds003126 v1.4.0`.
- `95b8c54` & `6ed2680`: Prompt 5 `ETDD70` preprocessing, `ds003126` eligibility audit, storage safety, hybrid configs.
- `5a17b25` & `51b6680`: Prompt 5.1 portable MRI runners, Colab template, and `ETDD70` zero-gaze QC audit.

---

## 2. Current Session Log (2026-12-18) — Prompt 6A: ETDD70 Feature Extraction & Leakage Audit

- Implemented `src/dyslec/features/{__init__,etdd70}.py`, `configs/features/etdd70.yaml`, `configs/experiments/etdd70_prompt7a_template.yaml`, `scripts/extract_etdd70_features.py`, and `tests/unit/test_etdd70_features.py`.
- Executed `extract_etdd70_features.py` locally (`43.388 s`, `1096.02 MB` peak traced memory, `513.71 KB` total outputs, `57.59 GB` free disk remaining).
- Generated `70`-participant tables (`35` dyslexic, `35` non-dyslexic): `33` features/task, `99` combined 3-task, `103` with contrasts, `12` separate QC/pupil features, `0` missing/inf values, `0` forbidden identifiers.
- Identified `3` constant columns (`*_n_between_line_regress_trial == 0`) and `26` redundant collinear pairs (`|r| >= 0.98`) for Stage C / in-fold handling in Prompt 7A.
- Manually cross-checked extracted features for subjects `1003` and `1009` against source Parquet files with exact agreement.
- Created `ETDD70_FEATURE_EXTRACTION_REPORT.md`, `FEATURE_DICTIONARY.md`, `FEATURE_LEAKAGE_AUDIT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped before model training or hyperparameter tuning; awaiting approval for **Prompt 7A**.

---

## 3. Prompt 7A Session Log (2026-12-18) — ETDD70 Model Training & Nested CV

- Installed `pyarrow==25.0.1` and `nibabel==5.4.2` in active Python 3.10 environment and re-acquired/preprocessed/extracted the `70`-participant `ETDD70` feature tables locally (`35` dyslexic, `35` non-dyslexic).
- Implemented `src/dyslec/experiments/{models,metrics,plotting,etdd70_runner}.py`, `configs/training/etdd70_prompt7a.yaml`, `scripts/train_etdd70.py`, and `tests/unit/test_etdd70_training.py`.
- Executed `train_etdd70.py` locally (`415.15 s` / `6.92 min`, `10.536 MB` experiment artifacts, `13.35 GB` free disk remaining): `30 / 30` configurations + `E4` nested model selection completed with `0` failures (`3,025` candidate evaluations, `150` saved fold pipelines).
- Primary `E4_combined_3task` (`99` features): `nested_model_selection` achieved `0.8345 ± 0.1517` outer balanced accuracy (`0.8759` pooled ROC-AUC); `logistic_regression` achieved `0.8762 ± 0.0877` (`0.9184` pooled ROC-AUC, `+0.0488` train-outer gap), outperforming tree ensembles (`0.7538–0.7948`, `+0.1623` to `+0.1967` gaps).
- Created `ETDD70_MODEL_TRAINING_REPORT.md`, `NESTED_CV_VALIDATION_REPORT.md`, `MODEL_COMPARISON_REPORT.md`, `OVERFITTING_AND_LEAKAGE_REPORT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped before SHAP analysis, label permutation testing, or final research claims; awaiting approval for **Prompt 8A**.

---

## 4. Prompt 8B Session Log (2026-12-18) — Advanced Evaluation, Ablation, Feature Reduction & Robustness

- Verified repository state: Prompt 7A outputs intact (`ced438a7efbd80ef`, `8d307d66bce9949c`, `9b88fd9af24a25ab`, `5a7aeb765c9ccaf9`); Prompt 8A (SHAP & label permutation) not yet executed.
- Implemented `src/dyslec/experiments/prompt8b/{__init__,core,experiments_ab,experiment_c,experiment_d,stats_and_plots,runner}.py`, `configs/training/etdd70_prompt8b.yaml`, `scripts/run_etdd70_prompt8b.py`, and `tests/unit/test_etdd70_prompt8b.py`.
- Executed Experiments A–D serially (`n_jobs=1`) on identical Prompt 7A outer splits (`outputs/experiments/etdd70_prompt8b/`, `1.446 MB` total new outputs, `17.38 GB` free disk remaining):
  - **Exp A (Baselines):** `4`-feature `T4` core (`0.8581 ± 0.0854` fixed `C=1`) and `24`-feature 3-task classic (`0.8794 ± 0.0904` tuned LR) matched `99`-feature `E4` `LogisticRegression` (`0.8714` pooled bal acc, `p_mcnemar=1.000`).
  - **Exp B (7-Way Task Ablation):** `T4`-containing combinations (`T4` `0.8470`, `T1+T4` `0.8544`, `T4+T5` `0.8526`, `T1+T4+T5` `0.8345` nested selection) outperformed `T4`-absent sets (`T1` `0.7990`, `T5` `0.8101`, `T1+T5` `0.7972`).
  - **Exp C (In-Fold Feature Reduction):** Compact `K=5–15` sets (`f_classif k=5` `0.8619`, `l1_logreg k=15` `0.8637`) matched full `E4`, with stability rising from `Jaccard 0.250–0.579` (`K<=15`) to `0.631–0.717` (`K=25`).
  - **Exp D (Robustness & Calibration):** `StandardScaler`/`MinMaxScaler` proved critical (`scaler=none` dropped LR to `0.7540`); `E4` `LogisticRegression` achieved best Brier (`0.1184`) without extra in-fold calibration (`0.1340–0.1358`).
  - **Statistical Evaluation:** `E4` nested selection (`p_mcnemar_holm=0.0081`) and `E4` `LogisticRegression` (`p_mcnemar_holm=0.0012`) significantly outperformed `DummyClassifier`, while no ML-vs-ML or ablation comparison survived Holm–Bonferroni correction at `N=70`.
- Created `ETDD70_BASELINE_COMPARISON_REPORT.md`, `ETDD70_TASK_ABLATION_REPORT.md`, `ETDD70_FEATURE_REDUCTION_REPORT.md`, `ETDD70_ROBUSTNESS_REPORT.md`, `ETDD70_STATISTICAL_EVALUATION_REPORT.md`, `ETDD70_PROMPT8B_FINAL_REPORT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 5. Prompt 8A Session Log (2026-12-19) — SHAP Explainability, Stability & Label Permutation Pilot

- Implemented `src/dyslec/experiments/prompt8a/{__init__,shap_eval,stability,permutation_test,runner}.py`, `configs/training/etdd70_prompt8a.yaml`, `scripts/run_etdd70_prompt8a.py`, and `tests/unit/test_etdd70_prompt8a.py`.
- Executed Experiments A & B serially (`n_jobs=1`, `668.944 s`) on untouched Prompt 7A `E4` pipelines:
  - **Exp A (SHAP):** `T4_Meaningful_Text` contributed largest mean normalized `|SHAP|` share (`0.3808 ± 0.1613` primary nested selection; `0.3889 ± 0.1501` fixed `LogisticRegression`). Top consistent contributors included `T4_reading_speed_aoi_per_sec`, `T4_backward_sacc_prop`, `T1_reading_speed_aoi_per_sec`, `T4_subline_mean_revisits`, and `T5_median_fix_dur_ms`.
  - **Exp B (Stability & Held-Out Perm Imp):** Cross-fold Spearman stability `0.4318` (fixed LR) and `0.3572` (nested selection); SHAP vs held-out balanced-accuracy permutation drop agreement `ρ=0.6788` (fixed LR) and `ρ=0.5044` (nested selection); documented `7` collinear clusters (`|r| >= 0.90`).
- Executed Experiment C (`20`-permutation pilot of full `5×3` nested model selection, `20/20` valid, `0` failed, `79,494.5 s` wall-clock including host sleep): null mean `0.4830 ± 0.0599` (max `0.6093`) vs observed `0.8345` (`0/20` ≥ observed, pilot `p=0.0476`; no significance claimed from `N=20` pilot; `1,000` serial permutations infeasible locally).
- Verified Prompt 7A and Prompt 8B SHA-256 checksums unchanged (`1.188 MB` outputs, `14.48 GB` free disk remaining).
- Created `ETDD70_EXPLAINABILITY_REPORT.md`, `ETDD70_FEATURE_IMPORTANCE_STABILITY.md`, `ETDD70_PERMUTATION_TEST_REPORT.md`, `ETDD70_PROMPT8A_VALIDATION_REPORT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 6. Prompt 8C Session Log (2026-12-19) — Project-Wide System Audit & Publication Readiness

- Completed full preservation-first audit across `src/dyslec/` (`35` modules, `0` circular imports), `configs/`, `scripts/` (`58` Python files `py_compile` OK), `data/`, and `outputs/`.
- Fixed missing core dependency `"pyarrow>=14.0"` in `pyproject.toml` (`f03db67`) and added `tests/unit/test_project_health_audit.py` (`6b6a3e3`).
- Reconciled `E4` `LogisticRegression` ROC-AUC (`0.938350 ± 0.080622` fold-mean vs. `0.918367` pooled OOF) as exact expected aggregation behavior across heterogeneous fold probability scales (Fold 4 `L1 C=0.1` compression).
- Verified all Prompt 7A, 8A, and 8B output SHA-256 checksums unchanged and ran full `pytest -v` (`46 passed in 70.83s`; legacy `model/test_model.py` NOT RUN due to missing optional `tensorflow`).
- Created `ETDD70_FINAL_RESEARCH_RESULTS.md`, `ETDD70_PROMPT8C_FINAL_AUDIT.md`, `ETDD70_PUBLICATION_READINESS_CHECKLIST.md`, `DYSLEC_PROJECT_HEALTH_AND_ARCHITECTURE_AUDIT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 7. Prompt 9A Session Log (2026-12-19) — ds003126 MRI Verification, Backend Audit & HPC/Cloud Plan

- Audited repository state (`e85f229`), verified all Prompt 7A/8A/8B/8C commits and SHA-256 digests intact, and froze ETDD70.
- Verified local environment (`11.78 GB` free disk, `Docker 28.4.0` / `WSL2` access denied locally, `fmriprep`/`freesurfer`/`fsl`/`ants`/`nilearn`/`pybids`/`dipy` absent) and recorded `data/raw/ds003126/` as absent in the local clone (`NOT RUN` for local file-level BIDS/checksum checks; historical `v1.4.0` records preserved separately from verified local facts).
- Hardened `StorageManager.get_free_disk_gb` (handles nonexistent scratch paths) and `select_eligible_participants` (`modality="smri"|"task_fmri"`), plus added `tests/unit/test_ds003126_readiness.py` (`beca358`).
- Verified full regression suite (`48 passed`) with zero ETDD70 changes.
- Created `DS003126_DATASET_AUDIT.md`, `DS003126_ENVIRONMENT_READINESS.md`, `DS003126_PREPROCESSING_PLAN.md`, `DS003126_FEATURE_EXTRACTION_PLAN.md`, `DS003126_EXPERIMENTAL_DESIGN.md`, `DYSLEC_MRI_BACKEND_INTEGRATION_AUDIT.md`, `DS003126_PROMPT9A_VALIDATION_REPORT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped before downloading `ds003126`, running `fMRIPrep`, or extracting MRI features; awaiting approval for Prompt 9B on HPC/cloud.

---

## 8. Prompt 9B Session Log (2026-12-20) — Google Colab Workspace, Gated Acquisition & Container Feasibility Audit

- Verified Prompt 8C (`f03db67`, `6b6a3e3`, `e85f229`) and Prompt 9A (`beca358`, `1823ced`) commits intact and confirmed all ETDD70 output SHA-256 checksums unchanged (`7A_results=ced438a7efbd80ef`, `7A_splits=8d307d66bce9949c`, `8A_perm=b2e4bc3aa3f12d1e`, `8A_shap=f45d2b93e810d3c3`, `8B_boot=1299b647716258a8`, `8B_paired=73db5abbd389fb92`).
- Implemented `src/dyslec/preprocessing/colab_mri.py` (runtime/Drive/local storage budget assessment, dataset discovery, SHA-256 manifest verification, dynamic recount + 6 missing-events BOLD runs audit, non-privileged `Docker`/`Apptainer`/`Singularity` container feasibility gate, redacted FreeSurfer license validation, deterministic pilot selection, and post-run derivative/confounds/checksum validation).
- Updated `scripts/acquire_ds003126.py` with explicit `confirm_download=False` safety gate (`CONFIRM_DATASET_DOWNLOAD`) and Colab path flags, plus optional path overrides in `scripts/audit_ds003126_cohort.py`.
- Created 15-section reproducible notebook `notebooks/mri/DS003126_Colab_Environment_and_Preprocessing_Pilot.ipynb` (`19a4e0d`) and added `tests/unit/test_colab_mri_pilot.py` (`54 passed in 68.19s` across full `pytest -q`).
- Local runtime & container probe recorded `11.62 GB` free disk, `7.70 GB` RAM, `Docker 28.4.0` daemon inaccessible (`BLOCKED`), `apptainer`/`singularity`/`fmriprep`/`bids-validator` unavailable, and raw `ds003126` absent locally (`NOT RUN` for live Colab execution and `fMRIPrep` pilot).
- Created `DS003126_COLAB_ENVIRONMENT_REPORT.md`, `DS003126_COLAB_DATASET_VERIFICATION_REPORT.md`, `DS003126_COLAB_BIDS_VALIDATION_REPORT.md`, `DS003126_COLAB_CONTAINER_READINESS_REPORT.md`, `DS003126_COLAB_PILOT_REPORT.md`, `DS003126_COLAB_EXECUTION_GUIDE.md`, `DS003126_PROMPT9B_VALIDATION_REPORT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 9. Prompt 9C Session Log (2026-12-20) — Offline MRI Pipeline Implementation & Synthetic Validation

- Implemented `src/dyslec/preprocessing/mri_qc.py` (`MRIQualityController`), `src/dyslec/features/mri_schemas.py` (`validate_mri_feature_table`, `combine_smri_and_fmri_tables`, `SYNTHETIC_PROVENANCE_TAG` isolation), `src/dyslec/features/mri_structural.py` (`StructuralMRIFeatureExtractor` + fold-local `ETIVResidualizer`), `src/dyslec/features/mri_task_fmri.py` (`TaskFMRIFeatureExtractor` + events/confounds/design/contrast/fixed-effects pooling), and `src/dyslec/experiments/mri_interface.py` (`MRIMLExperimentInterface` rejecting `SYNTHETIC_TEST_ONLY` by default via `SyntheticDataGuardError`).
- Added deterministic `SYNTHETIC_TEST_ONLY` software fixtures (`tests/fixtures/synthetic_mri.py`, seed `90210`) and comprehensive unit/integration checks (`tests/unit/test_mri_offline_pipeline.py`) committed in `c2553a5`.
- Verified `python -m compileall -q src scripts tests` exit `0`, full regression suite **`57 passed in 95.43s`** (`0` failures, `0` skipped), and ETDD70 SHA-256 digests unchanged (`7A_results=ced438a7efbd80ef`, `7A_splits=8d307d66bce9949c`, `8A_perm=b2e4bc3aa3f12d1e`, `8A_shap=f45d2b93e810d3c3`, `8B_boot=1299b647716258a8`, `8B_paired=73db5abbd389fb92`).
- Created `DS003126_PROMPT9C_OFFLINE_IMPLEMENTATION_REPORT.md`, `DS003126_STRUCTURAL_FEATURE_PIPELINE.md`, `DS003126_TASK_FMRI_PIPELINE.md`, `DS003126_MRI_QC_FRAMEWORK.md`, `DS003126_MRI_FEATURE_SCHEMA.md`, `DS003126_SYNTHETIC_VALIDATION_REPORT.md`, `DS003126_MRI_REMAINING_BLOCKERS.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`. No real MRI data processed and no MRI scientific results generated.

---

## 10. Revised Prompt 9C Session Log (2026-12-20) — Kaggle-First Zero-Budget Cloud Architecture

- Preserved all prior Prompt 9C (`c2553a5`, `7b65a16`) and Prompt 9B (`19a4e0d`, `4f95b60`) implementations, synthetic tests, and documentation.
- Researched live platform docs: **Kaggle Notebooks** (`4` vCPUs, `~29–30 GB` RAM, `/kaggle/working` `20 GB` output cap, `12h` max session, phone-verified Internet, no nested Docker/Apptainer daemon), **Neuroscience Gateway (`nsgportal.org`)** (free academic/student Singularity HPC with `FreeSurfer` + REST API, pending user registration), and **Google Colab Free** (`~12.7 GB` RAM, Docker unsupported, Drive optional).
- Implemented `configs/environments/kaggle.yaml`, `src/dyslec/preprocessing/kaggle_mri.py` (`run_kaggle_runtime_diagnostics`, `assess_kaggle_storage_budget`, `verify_openneuro_confirmation_gate`, `ResumableCohortBatchManager`), `4` modular Kaggle notebooks (`notebooks/mri/Kaggle_Runtime_Diagnostics.ipynb`, `DS003126_Kaggle_Real_Data_Pilot.ipynb`, `DS003126_Kaggle_Batch_Processing.ipynb`, `DS003126_Kaggle_Feature_Extraction.ipynb`), and `tests/unit/test_kaggle_mri_pipeline.py` (`60dc907`).
- Verified full regression suite **`61 passed in 81.24s`** (`0` failures, `0` skipped) and ETDD70 SHA-256 digests unchanged (`ced438a7efbd80ef`, `8d307d66bce9949c`, `b2e4bc3aa3f12d1e`, `f45d2b93e810d3c3`, `1299b647716258a8`, `73db5abbd389fb92`).
- Created `DS003126_KAGGLE_RUNTIME_FEASIBILITY.md`, `DS003126_CLOUD_STORAGE_STRATEGY.md`, `DS003126_FMRIPREP_COMPATIBILITY_REPORT.md`, `DS003126_REAL_DATA_PILOT_PLAN.md`, `DS003126_BATCH_RECOVERY_DESIGN.md`, `DS003126_ZERO_BUDGET_EXECUTION_PLAN.md`, `DS003126_UPDATED_EXECUTION_BLOCKERS.md`, `DS003126_REVISED_PROMPT9C_REPORT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 11. Prompt 9E Session Log (2026-12-20) — Antigravity-Only Execution Controller & MRI Pipeline Bridge

- Audited live environment (`antigravity_controller.py doctor`): GitHub `git.EXE` (`VERIFIED_AND_WORKING`, ahead of `origin/main`), `requests 2.33.1` & `nibabel 5.4.2` present, `gh` / `kaggle` CLI / `nilearn` / `pybids` absent, Kaggle/NSG credentials unconfigured (`AUTHENTICATION_REQUIRED`), local Docker daemon inaccessible (`BLOCKED`, `12.07 GB` free disk), ETDD70 SHA-256 digests intact (`match=True`).
- Implemented `src/dyslec/automation/` (`AntigravityExecutionController`, `GitHubSyncClient`, `KaggleAPIClient` CLI+REST, `NSGRestClient` CIPRES REST+XML) and `scripts/antigravity_controller.py` (`doctor`, `verify-etdd70`, `push-github`).
- Implemented BOLD-to-ROI masking (`extract_masked_roi_timeseries`) and `S2` GM probability fallback (`extract_volumetric_gm_roi_summaries`) in `src/dyslec/features/mri_roi_masker.py`, wired cleanly into `TaskFMRIFeatureExtractor` and `mri_schemas.py` (`smri_gmprob_`).
- Added integration/mocked lifecycle tests (`tests/unit/test_prompt9e_automation_and_masker.py`); full suite **`64 passed in 71.28s`** (`0` failures, `0` skipped) and `compileall` exit `0`.
- Created `PROMPT_9E_EXECUTION_REPORT.md`, `ANTIGRAVITY_EXECUTION_CONTROLLER.md`, `EXTERNAL_SERVICE_INTEGRATION_REPORT.md`, `MRI_PIPELINE_READINESS.md`, `AUTOMATION_AND_AUTHENTICATION_STATUS.md`, `NEXT_EXECUTION_PLAN.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 12. Prompt 9D Session Log (2026-12-20) — Automated Third Dataset Discovery & Verification

- Built metadata-only API verifier `scripts/verify_third_dataset_candidates.py` inspecting OpenNeuro CRN GraphQL + `participants.tsv`/`dataset_description.json`/`phenotype/`, Figshare REST v2, Zenodo REST, and Mendeley Data API with zero large raw downloads.
- Audited `10` candidates (`THIRD_DATASET_CANDIDATES.csv`):
  - **Primary (Exploratory Adult MRI Only):** `ds005577` (`v1.0.0`, `CC0`, `42.853 GB`, `70` adults `35 control / 35 dyslexia`, `17–37` yrs).
  - **Backup (Exploratory Adult MRI Only):** `ds004786` (`v1.0.1`, `CC0`, `31.683 GB`, `40` adults `20 CTL / 20 DYS`, `20–29` yrs).
  - **Rejected:** `ds006636` (`N=204`, `participants.tsv` has only `participant_id`, `0` phenotype files), `ds009097` (`N=15`, `0` controls), `ds005341` (`121.195 GB`, ambiguous `code` column), `ds003604` (`678.673 GB`, no dyslexia diagnosis col), Figshare `3521379` (`license=null` in API), `taran_2024` (`BLOCKED_PENDING_PERMISSION`), Mendeley `7j7n2r2zcm.3` (`0` files in API), Dyslexia Data Consortium (manual DUA gate).
- Recommended proceeding primarily with the two verified pediatric datasets (`ETDD70` + `ds003126`) for early detection, reserving `ds005577` strictly for optional post-`ds003126` adult cross-cohort comparison.
- Created `THIRD_DATASET_CANDIDATES.csv`, `THIRD_DATASET_VERIFICATION_REPORT.md`, `THIRD_DATASET_ACCESS_AND_LICENCE_REPORT.md`, `THIRD_DATASET_SCIENTIFIC_SUITABILITY.md`, `tests/unit/test_third_dataset_verification.py`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 13. Prompt 10 Session Log (2026-12-20) — Live OpenNeuro `ds003126` Audit & Preprocessing Gate

- Ran Stage 1 infrastructure check (`antigravity_controller.py doctor`): GitHub `git.EXE` ready locally (`b0e6635`), Kaggle & NSG-R credentials unconfigured (`AUTHENTICATION_REQUIRED`), local Docker daemon inaccessible / `Apptainer`/`FreeSurfer`/`ANTs`/`nilearn` missing (`BLOCKED`, `13.77 GB` free disk).
- Built `src/dyslec/preprocessing/prompt10_mri.py` and `scripts/run_prompt10_pipeline.py` to execute live OpenNeuro `ds003126 v1.4.0` CRN metadata & file-tree audit (`MRI_PROCESSING_LOGS/`) without downloading large `.nii.gz` files locally.
- Verified live `ds003126 v1.4.0` (`CC0`, `3.839 GB`, `639` files): `58` participants (`22 TD`, `20 DL`, `16 SpD`), `58` T1w, `174` `ses-2` BOLD runs, `168` `_events.tsv` (`6` missing-events runs confirmed in `DL`), `has_fmap_directory=False`, `RepetitionTime=2.34 s`, `PhaseEncodingDirection="j-"`, `SliceTiming` absent (`--ignore slicetiming` required), pilot `sub-047EPKL011005` (`11` files, `68.36 MB`, trial types `["fixation", "pseudohomophone", "word"]`).
- Recorded real participant inventory in `MRI_PARTICIPANT_MANIFEST.csv` and honest `derivatives_generated=False` ledger in `REAL_MRI_DERIVATIVES_MANIFEST.csv` (`BLOCKED` at Stage 3–5 awaiting remote container execution auth).
- Created `REAL_MRI_ACQUISITION_REPORT.md`, `REAL_MRI_PREPROCESSING_REPORT.md`, `REAL_MRI_QC_REPORT.md`, `REAL_MRI_PILOT_SUMMARY.md`, `MRI_PROCESSING_LOGS/`, `tests/unit/test_prompt10_pipeline.py`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 14. Prompt 10A Session Log (2026-12-20) — Live Endpoint Probes, Brainlife Discovery & Auth Gate

- Verified `main` cleanly (`db53889`, `ecb6f60`) and all `6` `ETDD70` SHA-256 digests unchanged (`match=True`).
- Probed live endpoints (`2026-12-20`): `NSG-R` `/tool` (`200 OK`, `23` tools — no `FREESURF_EXPANSE` or `FMRIPREP` in active public REST tools), `Kaggle API` (`401`, no token), `Brainlife API` (`200 OK`, hosts `brainlife/app-freesurfer` `58c56d92e13a50849b258801` and `brainlife/app-fmriprep` `5c61c69f14027a01b14adcb3`; local `npm.CMD` available, `bl` & `.jwt` absent).
- Added `NSGRestClient.list_public_tools()`, `BrainlifeClient`, and expanded `AntigravityExecutionController.check_infrastructure_availability()` (`local_system` CPU/RAM/disk/binaries/packages + FreeSurfer license check), plus `tests/unit/test_prompt10a_readiness.py` (`72 passed in 68.50s`).
- Created `PROMPT_10A_READINESS_AND_AUTH_REPORT.md` documenting exact external auth prerequisites (`GitHub GCM/SSH`, `Brainlife` `bl login`, `Kaggle` `kaggle.json`, `FreeSurfer` `license.txt`) and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 15. Prompt 10B Session Log (2026-12-20) — GitHub Sync, Live Brainlife `app-fmriprep` Audit & Pilot Gate

- Pushed local `main` (`d6ffc2d..7f264b5`) cleanly to `origin/main` using `git -c http.version=HTTP/1.1 -c http.postBuffer=524288000 push origin main` (avoiding Git HTTP/2 `HTTP 408` upload timeout) and updated `GitHubSyncClient.push_main()`.
- Inspected live Brainlife apps and `brainlife/app-fmriprep` entrypoint: verified `5c61c69f14027a01b14adcb3` (`fMRIPrep - Volume Output`, `nipreps/fmriprep:24.1.1` on `quartz @ IU`/`slurm147`), caught legacy `58c56d92e13a50849b258801` deprecation in favor of `5fe1056057aacd480f2f8e48` (`Freesurfer 7.1.1`), and implemented `BrainlifeClient.build_fmriprep_job_config()` enforcing `aroma=False`.
- Implemented `src/dyslec/preprocessing/prompt10b_mri.py` (`run_prompt10b_readiness_and_pilot_gate`) and `tests/unit/test_prompt10b_brainlife.py`; ran live readiness probe generating `MRI_PROCESSING_LOGS/prompt10b_execution.jsonl`, refreshing `MRI_PARTICIPANT_MANIFEST.csv`, and recording `derivatives_generated=False` / `status=BLOCKED` in `REAL_MRI_DERIVATIVES_MANIFEST.csv`.
- Created `PROMPT_10B_FINAL_EXECUTION_REPORT.md` and updated `REAL_MRI_ACQUISITION_REPORT.md`, `REAL_MRI_PREPROCESSING_REPORT.md`, `REAL_MRI_QC_REPORT.md`, `REAL_MRI_PILOT_SUMMARY.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 16. Prompt 10C Session Log (2026-12-20) — Brainlife Account Eligibility Check & Pilot Execution Gate

- Verified `b52c2d4` on `main` and all `6` frozen `ETDD70` SHA-256 digests (`match=True`).
- Extended `BrainlifeClient` (`inspect_account_eligibility()`, `run_bl_cli()`) and built `src/dyslec/preprocessing/prompt10c_mri.py` + `scripts/run_prompt10c_pilot.py` + `tests/unit/test_prompt10c_pilot.py`.
- Ran `scripts/run_prompt10c_pilot.py`: re-verified `sub-047EPKL011005` (`11` files, `68.36 MB`), `12.79 GB` free local storage (`storage_ok=True`), `app-fmriprep` (`5c61c69f14027a01b14adcb3`, `aroma=False`), and preserved QC thresholds (`mean FD <= 0.5 mm`, outliers `<= 25%`); stopped safely at `BLOCKED` (`MRI_PROCESSING_LOGS/prompt10c_execution.jsonl`) because `bl` CLI, Brainlife JWT, account eligibility, `--project-id`, and explicit upload/job authorizations are not yet provided.
- Created `PROMPT_10C_PILOT_EXECUTION_REPORT.md` and updated `REAL_MRI_ACQUISITION_REPORT.md`, `REAL_MRI_PREPROCESSING_REPORT.md`, `REAL_MRI_QC_REPORT.md`, `REAL_MRI_PILOT_SUMMARY.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.

---

## 17. Prompt 10C-PRE Session Log (2026-12-22) — New Laptop Migration & Environment Restoration

- Audited migrated Windows 11 laptop (`12` CPUs, `15.70 GB` RAM, `RTX 4050 6141 MiB`, `63.24 GB` free disk, `Python 3.13.12`, `Git 2.53.0`, `gh` logged in as `garvit000`, `npm` present; Docker/WSL2 Linux distro/Brainlife CLI/Kaggle JSON/NSG env vars/FreeSurfer licence absent).
- Verified `main` cleanly synced at `59ccb55` (`0` ahead, `0` behind `origin/main`, zero hardcoded old-laptop paths in `src/`/`configs/`/`scripts/`).
- Created gitignored `.venv` and installed `[ml,dev]` + `nibabel`, `nilearn`, `requests`; diagnosed `scikit-learn 1.10.0` (`penalty=` removal) & `nilearn 0.14.1` incompatibility, pinned `.venv` to `scikit-learn==1.7.2` + `nilearn==0.13.1`.
- Verified `compileall` exit `0`, `.venv` `pytest` **`75 passed, 2 skipped, 1 failed`** (`test_bold_mask_atlas_bridge_and_s2_gm_fallback` fails due to `nilearn 0.13.1` `NiftiLabelsMasker.labels_` including background `0` in `mri_roi_masker.py:63`), `ETDD70` raw `6/6` SHA-256, `ds003126` pilot `11/11` SHA-256, and `verify-etdd70` `0/6` (gitignored `outputs/experiments/` pending transfer from old laptop).
- Created `NEW_LAPTOP_SETUP_REPORT.md`, `NEW_LAPTOP_AUTHENTICATION_STATUS.md`, `NEW_LAPTOP_MISSING_FILES.md`, `PROMPT_10C_READINESS_REPORT.md`, and updated `PROJECT_STATUS.md`, `DEVELOPMENT_LOG.md`.
- Stopped before executing Prompt 10C.
