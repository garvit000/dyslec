# Development Log

**Repository:** `https://github.com/garvit000/dyslec`

---

## 1. Git History Summary (Existing Repository)

| Commit | Summary | Key Changes |
| :--- | :--- | :--- |
| `81759a2` | `fix issues` | Added original Kaggle notebook export (`eeg-analysis-of-confusion-for-dyslexia-diagnosis.py`) and initial `model/train.py` |
| `3eb188e` | `Model file` | Committed initial `model/dyslexia_model.h5` (12,435,968 bytes) |
| `f6134fe` | `update run module` | Expanded `model/run.py` inference CLI and `model/test_model.py` |
| `11fbf34` | `fix oneDNN error` | Added `TF_ENABLE_ONEDNN_OPTS=0` handling in `model/run.py` |
| `8141d8d` | `Don't ignore requirements file` | Updated `.gitignore` to track `model/requirements.txt` |
| `03db655` | `Add requirements file` | Added `model/requirements.txt` |
| `645720c` | `Update readme with usage instructions` | Expanded `README.md` with usage instructions |
| `3abd269` | `update the model` | Updated `model/dyslexia_model.h5` (12,434,336 bytes) |
| `4ad1a78` | `feat: restore training pipeline and reproduce baseline model` | Restored training pipeline; renamed `model/model.py` → `model/view_fmri.py` |
| `b74856e` | `Fix broken tests, scaler persistence, and plotting` | Fixed `train.py` to fit `StandardScaler` on training split only, persist `scaler.joblib` & `features.json`, fix plotting axes, update `run.py` custom layer shims and `test_model.py`, and document `SubjectID`/`VideoID` caveat in `README.md` |

---

## 2. Current Research Session Log (2026-12-16)

### Phase 1: Scientific Direction & Literature Grounding
- Inspected repository layout and dataset documentation (`README.md`, `model/datasets/eye-tracking/README.md`, `model/datasets/hand-writing/data.yaml`, `model/view_fmri.py`).
- Verified academic literature and DOIs for `ETDD70`, OpenNeuro `ds003126`, `Confused-EEG`, eye-tracking ML benchmarks, neuroimaging ML benchmarks, data leakage, augmentation, and XAI.
- Created scientific direction deliverables (without modifying any existing source files):
  - `RESEARCH_OBJECTIVES.md`
  - `RESEARCH_GAP.md`
  - `LITERATURE_REVIEW.md`
  - `RESEARCH_QUESTIONS.md`
  - `PROPOSED_CONTRIBUTIONS.md`

### Phase 2: Complete Repository Audit (Current)
- Inspected all remaining source files (`model/train.py`, `model/run.py`, `model/test_model.py`, `model/eeg-analysis-of-confusion-for-dyslexia-diagnosis.py`, `model/requirements.txt`, `.gitignore`, `model/dyslexia_model.h5` metadata, and git log).
- Created audit and status deliverables (without modifying any existing source files):
  - `PROJECT_STATUS.md`
  - `EXISTING_ARCHITECTURE.md`
  - `DEVELOPMENT_LOG.md`
  - `REPOSITORY_AUDIT.md`
- **Next Step:** Awaiting user approval before implementing any code changes or new experiments.
