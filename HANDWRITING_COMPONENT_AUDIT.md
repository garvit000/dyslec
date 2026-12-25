# Handwriting Component Audit & Final Project Alignment

**Date:** 2026-12-25  
**Scope:** Read-only repository, Git-history, filesystem, and Stage 9D metadata audit  
**Decision for Today's Submission:** **`NO-GO` — Classify Handwriting as Future Work (Proposed Complementary Modality)**

> **Policy Verified:** Zero datasets downloaded, zero models trained, zero edits to `FINAL_RESEARCH_PAPER.md`, `FINAL_RESULTS_SUMMARY.md`, `FINAL_PRESENTATION.md`, or `README.md`, and zero Git commits/pushes performed.

---

## 1. Executive Summary & Go/No-Go Verdict

| Audit Question | Verified Finding |
|---|---|
| Was handwriting previously implemented or tested? | **No.** Only a single `139`-byte YOLO dataset stub (`model/datasets/hand-writing/data.yaml`) exists in the entire repository and Git history. |
| Are any handwriting datasets stored locally? | **No.** Zero images, annotations, CSVs, or archives exist under `data/`, `model/datasets/`, or `outputs/`. |
| Are any handwriting scripts, models, metrics, or tests present? | **No.** Zero preprocessing, feature extraction, training, inference, checkpoint, evaluation, or test files exist anywhere in `src/`, `scripts/`, `configs/`, `tests/`, or `model/`. |
| Previously audited public handwriting dataset | **Zenodo `14852659`** (*"Synthetic Dyslexia Handwriting Dataset (YOLO-Format)"*, `CC-BY-4.0`, `120.53 MB`). **Rejected in Stage 9D** as synthetic & character-level object detection (not real clinical participant diagnosis). |
| Are handwriting & eye-tracking participants matched? | **No.** Zero local handwriting participants exist, and Zenodo `14852659` is synthetic (no participant IDs). **No participant-level multimodal fusion is possible or claimed.** |
| Can a genuine, scientifically valid handwriting experiment be completed today? | **`NO-GO`.** Using synthetic letter-reversal YOLO data would weaken the paper's core scientific integrity (real-cohort, leakage-resistant participant-level validation), and acquiring/auditing a new clinical pediatric handwriting dataset with open licensing and IRB-clear participant IDs is infeasible without jeopardizing today's verified submission. |

---

## 2. Complete Repository & Git-History Inventory

### Only Existing Handwriting Artifact
- **Path:** `model/datasets/hand-writing/data.yaml` (`139` bytes)
- **Git Commit:** `95b24ab` (`2026-03-12`, commit message: `misc`)
- **Full Contents:**
  ```yaml
  train: /kaggle/working/synthdata/images/train
  val: /kaggle/working/synthdata/images/val
  nc: 3
  names: ['Normal','Reversal','Corrected']
  ```
- **Assessment:** Points to a non-existent Kaggle temporary path (`synthdata`) with 3 character-level classes (`Normal`, `Reversal`, `Corrected`). No accompanying notebook, script, `README`, or dataset exists.

### Documentation Mentions Only
- `RESEARCH_GAP.md` (line 10): Mentions handwriting once in general literature-review context.
- `THIRD_DATASET_ACCESS_AND_LICENCE_REPORT.md` (Stage 9D) & `outputs/datasets/prompt9d_metadata_audit.json` (lines 338–345): Record rejection of Zenodo `14852659` (*"Wrong Modality / Synthetic YOLO"*).
- `README.md` (prior to finalization): Briefly noted handwriting held exploratory docs only.

### Missing Requirements for Any Future Handwriting Module
1. Real (non-synthetic), openly licensed clinical pediatric handwriting dataset with verified participant IDs and confirmed diagnostic labels (dyslexic vs. non-dyslexic).
2. Dataset configuration (`configs/datasets/<handwriting_id>.yaml`), registry entry, checksum manifest, and licence audit.
3. Quality-control & preprocessing module (image normalization, page/word segmentation, scanner/pen-capture artifact handling).
4. Scientifically justified feature extractor (dynamic kinematics if tablet-captured, or validated spatial/morphological/reversal descriptors if static scans).
5. Participant-level `5 × 3` nested CV pipeline (preventing multiple characters/words from one child leaking across train/test splits).
6. Unit tests, explainability outputs, and frozen provenance manifest.

---

## 3. Previously Audited Handwriting Candidate (Metadata Only — Not Downloaded)

| Field | Value (from `outputs/datasets/prompt9d_metadata_audit.json`) |
|---|---|
| Source | Zenodo `14852659` (`https://doi.org/10.5281/zenodo.14852659`) |
| Title | *Synthetic Dyslexia Handwriting Dataset (YOLO-Format)* |
| Access / Licence | `open` / `cc-by-4.0` |
| Size / Files | `1` file, `120.53 MB` |
| Task & Labels | Character-level bounding-box detection (`Normal`, `Reversal`, `Corrected`) |
| Suitability Verdict | **UNSUITABLE for clinical dyslexia classification.** Synthetic data cannot validate early human screening, labels mark letter shapes rather than diagnosed children, and participant-level cross-validation/fusion is impossible. |

*(Note: Other checked Zenodo hits `5361049` and `5361479` are `"access_right": "restricted"` with no open licence. Local untracked folder `reference paper/` contains unrelated `CSSR_Survivor_Detection_Paper*` files only.)*

---

## 4. Scientifically Defensible Final Project Architecture (Completed vs. Proposed)

Dropping `taran_2024` from active implementation leaves a clean, completely honest three-pillar architecture where **every completed vs. proposed status is transparently separated**:

| Pillar / Modality | Dataset / Path | Current Status | Role in Final Submission |
|---|---|---|---|
| **1. Eye-Tracking** *(Completed Core Benchmark)* | `ETDD70` (`CC-BY-4.0`, `n = 70` children, `35/35`) | **`COMPLETED & FROZEN`** | Full `5 × 3` nested CV, 6 models, 20-perm preliminary null (`p = 0.0476`), SHAP, ablations, calibration, bootstrap CIs, Holm tests (`results/etdd70_frozen/`, `98` tracked files). |
| **2. Neuroimaging (Task-fMRI + T1w sMRI)** *(Preprocessing & QC Track)* | OpenNeuro `ds003126 v1.4.0` (`CC0`, `n = 58`: `22 TD / 20 DL / 16 SpD`) | **`PILOT + MRIQC COMPLETE; COHORT PENDING`** | Genuine Neurodesk **`fMRIPrep 25.2.8`** pilot (`sub-047EPKL011005`, zero pipeline errors, STC applied on `3/3` runs, motion QC **FAIL** `3/3` runs) + `MRIQC 22.0.6` screening (`58/58`). `Prompt 11C` (`sub-047EPKL014062`) preflight-complete. Full-cohort ML **uncompleted**. |
| **3. Handwriting** *(Proposed Future Modality)* | Stub only (`model/datasets/hand-writing/data.yaml`) | **`PROPOSED / FUTURE WORK`** | Requires openly licensed, non-synthetic pediatric handwriting dataset with verified participant IDs before implementation. |
| **Legacy Baseline** *(Isolated)* | `Confused-EEG` (`model/`) | **`PRESERVED & SEPARATE`** | Original adult cognitive-confusion Keras network (`SubjectID`/`VideoID`); not a dyslexia biomarker. |
| **Dropped / Deferred** | `taran_2024` (`yastrip/ml-dyslexia-cortex`) | **`DROPPED (BLOCKED_PENDING_PERMISSION)`** | Read-only leakage audit retained in `PROMPT_12_TARAN_AUDIT_AND_DECISION.md`; zero participant data downloaded. |

*Multimodal Fusion Disclosure:* Because `ETDD70`, `ds003126`, and any future handwriting cohort involve **disjoint participants**, the project must **not** claim participant-level multimodal fusion.

---

## 5. Preservation Verification & Recommended Action Today

- **Frozen `ETDD70` checksums (`verify-etdd70`):** **`6 / 6` match unchanged** (`7A_results`, `7A_splits`, `8A_perm`, `8A_shap`, `8B_boot`, `8B_paired`).
- **Genuine `ds003126` `fMRIPrep 25.2.8` pilot & QC outputs:** Untouched.
- **Recommended Action for Today's Submission:**
  1. **Do NOT attempt to add a synthetic handwriting experiment.** Keep your submission focused on the verified, leakage-resistant `ETDD70` benchmark + genuine `ds003126` `fMRIPrep 25.2.8` pilot & `MRIQC` screening + `Dyslexia_Detection.py` audit.
  2. List **Handwriting** clearly as **Future Work** (citing `model/datasets/hand-writing/data.yaml` as a placeholder only and explaining why synthetic Zenodo `14852659` was excluded).
  3. Confirm if you want `HANDWRITING_COMPONENT_AUDIT.md` (and any small Future Work wording update noting `taran_2024` dropped / handwriting deferred) committed in a final lightweight doc commit.
