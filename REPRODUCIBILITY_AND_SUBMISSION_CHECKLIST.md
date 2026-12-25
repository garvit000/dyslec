# Reproducibility Guide & Final Submission Checklist

**Date:** 2026-12-25 | **Repository:** `https://github.com/garvit000/dyslec` | **Latest Pushed Commit:** `af777bd` (`origin/main`)

---

## 1. Exact Reproduction Instructions

### A. Environment Setup (Windows 11 / Python 3.13.12 `.venv`)
```powershell
git clone https://github.com/garvit000/dyslec.git
cd dyslec
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[ml,dev]" nibabel nilearn requests
.\.venv\Scripts\python.exe -m pip install scikit-learn==1.7.2
```
*(Note: `scikit-learn==1.7.2` is pinned to match the frozen `Prompt 7A` environment and avoid the `scikit-learn 1.10.0` `LogisticRegression(penalty=...)` removal.)*

### B. Verify Frozen `ETDD70` Results & Integrity (No Retraining Required)
```powershell
.\.venv\Scripts\python.exe scripts/antigravity_controller.py verify-etdd70
.\.venv\Scripts\python.exe -m compileall -q src scripts tests
.\.venv\Scripts\python.exe -m pytest tests/unit -q --tb=no
```
- **Observed Results (2026-12-25):**
  - `verify-etdd70`: **`6 / 6` match** (`7A_results=ced438a7efbd80ef`, `7A_splits=8d307d66bce9949c`, `8A_perm=b2e4bc3aa3f12d1e`, `8A_shap=f45d2b93e810d3c3`, `8B_boot=1299b647716258a8`, `8B_paired=73db5abbd389fb92`).
  - `compileall`: exit `0`.
  - `pytest tests/unit`: **`77 passed, 0 skipped, 1 failed`** (`51.75 s`). **Exact root cause:** dependency-compatibility bug in `src/dyslec/features/mri_roi_masker.py:62-63` (`test_bold_mask_atlas_bridge_and_s2_gm_fallback`) — on `nilearn >= 0.13`, `NiftiLabelsMasker.labels_` includes `background_label=0` while `fit_transform()` omits the background column, causing `IndexError: index 2 is out of bounds for axis 1 with size 2`. Left unmodified pending explicit approval for the 1-line filter (`if int(lbl) != masker.background_label`). All `ETDD70` and QC tests pass; **do not claim all tests pass**.

### C. Published GitHub Mirror Verification (`results/etdd70_frozen/`)
- `97` verified lightweight artifacts (`6.929 MB`) + `SHA256_MANIFEST.csv` (`98` tracked files on `origin/main`).
- `97 / 97` source-to-mirror SHA-256 digests matched before commit (`f5735a9`).

### D. Reproducing the `ds003126` `fMRIPrep 25.2.8` Single-Subject Run (Neurodesk Play)
1. Sign in to https://play.neurodesk.org with GitHub; upload your personal FreeSurfer `license.txt` to `~/license.txt` (never commit it).
2. Run:
   ```bash
   curl -fSL https://raw.githubusercontent.com/garvit000/dyslec/main/scripts/neurodesk_subject_fmriprep.sh -o ~/neurodesk_subject_fmriprep.sh
   bash ~/neurodesk_subject_fmriprep.sh sub-047EPKL014062
   ```
3. Verify the downloaded `.tar.gz` against its `.sha256` sidecar, extract safely to `data/processed/ds003126/fmriprep-25.2.8/`, and run `MRIQualityController` (`mean FD <= 0.5 mm`, `FD > 0.5 mm <= 25.0%`).

---

## 2. Git Provenance Chain (Fast-Forward Only)

| Commit | Description |
|---|---|
| `59ccb55` | Prompt 10C Brainlife preflight & approval gate |
| `cbd1e00` | Prompt 10C-PRE new laptop migration reports |
| `1b9c4a0` | Prompt 10D audit, final report & `SHA256_MANIFEST.csv` |
| `f5735a9` | Prompt 10D mirror relocation (`98` tracked files on `origin/main`) |
| `5fadf30` | Neurodesk Play pilot config, script & guide |
| `d6efa8a` | Prompt 10E STC preservation, `--skip-bids-validation`, `.gitignore` license rules |
| `e18c7b3` | Prompt 10F `fMRIPrep 25.2.8` LTS upgrade & explicit `SUBJECTS_DIR` |
| `b1d825b` | Prompt 10G pilot QC report, 11A cohort plan, sequential runner, `*.tar.gz` gitignore |
| `af777bd` | Prompt 11B `MRIQC 22.0.6` screening & controlled 2-subject batch report |

---

## 3. Final Submission Checklist

- [x] `FINAL_RESEARCH_PAPER.md` — Complete paper with verifiable references & honest scope disclosure.
- [x] `FINAL_RESULTS_SUMMARY.md` — Executive summary + verified `.png` figure gallery links.
- [x] `FINAL_PRESENTATION.md` — 12-slide presentation deck with embedded verified figures.
- [x] `README.md` — Updated accurately for completed vs. pending tracks.
- [x] All paper metrics cross-checked directly against `results/etdd70_frozen/` CSV/JSON files.
- [x] All `6 / 6` frozen `ETDD70` checksums verified unchanged (`verify-etdd70`).
- [x] Genuine `fMRIPrep 25.2.8` pilot QC verified (`sub-047EPKL011005`, `PROMPT_10G_MRI_PILOT_QC_REPORT.md`).
- [x] `Prompt 11C` recorded honestly as **preflight complete, execution pending**.
- [x] Full-cohort MRI classification & cross-dataset multimodal fusion explicitly noted as **uncompleted**.
- [x] `taran_2024` maintained as `BLOCKED_PENDING_PERMISSION`.
- [x] Legacy `model/` (`Confused-EEG`) preserved untouched and clearly separated.
- [x] Security verified: `license.txt` moved to `C:\Users\Garvit\.freesurfer\license.txt` (user-only ACL); `*.tar.gz`, `*.sha256`, `data/`, `outputs/`, `*.jwt` excluded in `.gitignore`.
- [ ] **Pending User Review:** Review these final documents, approve final Git commit & push (never stage `DYSLEXIA_RESEARCH_TRANSFER/`, `TRANSFER_SHA256_MANIFEST.csv`, or `*.tar.gz`).
