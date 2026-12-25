# Prompt 12 — Taran et al. (2024) Feasibility, Licensing & Leakage Audit

**Date:** 2026-12-25  
**Source:** `https://github.com/yastrip/ml-dyslexia-cortex` (last pushed `2024-09-25T15:49:44Z`, `38,495 KB`)  
**Associated Paper:** Taran, N., Gatenyo, R., Hadjadj, E., Farah, R., & Horowitz-Kraus, T. (2024). *Distinct connectivity patterns between perception and attention-related brain networks characterize dyslexia: Machine learning applied to resting-state fMRI.* **Cortex**, 181, 216–232.  
**Decision:** **`BLOCKED_PENDING_PERMISSION — TASK B STOPPED (NO PARTICIPANT DATA DOWNLOADED, NO MODELS TRAINED)`**

---

## 1. Executive Feasibility Decision

| Audit Criterion | Live Verified Finding | Verdict |
|---|---|:---:|
| Public visibility | Files exist on GitHub (`14` `.txt`, `2` `.zip`, `1` `.sav`, `2` `.py`, `README.md`) | Accessible |
| Explicit data/code licence | GitHub API returns **`license: null`**; `README.md` grants **no** reuse or redistribution licence | **FAIL / UNSPECIFIED** |
| Paper data-sharing terms | Raw pediatric rs-fMRI data are restricted (available on reasonable request under IRB guidelines); supplementary tables report aggregate metrics | **RESTRICTED** |
| Ethical / permission gate | Public GitHub visibility without an explicit licence does **not** authorize secondary ML training on pediatric human neuroimaging/behavioural data | **BLOCKED** |
| Precomputed features | Preprocessed connectivity matrices exist (no raw MRI preprocessing needed) | Technically feasible *if* licensed |
| Participant ID linkage | `Dyslexia_Detection.py` assigns labels **positionally** (`0–51` control, `52–116` dyslexia) without keyed IDs | **UNVERIFIED** |

**Outcome:** Per Prompt 12 policy (*"Stop the TARAN experiment if data permissions or sample-level integrity cannot be established"*), **Task B was NOT executed**. Zero `.txt`, `.zip`, or `.sav` participant files were downloaded, zero models were trained, and `FINAL_RESEARCH_PAPER.md`, `FINAL_RESULTS_SUMMARY.md`, `FINAL_PRESENTATION.md`, and `README.md` remain **untouched and recoverable** with zero fabricated metrics.

---

## 2. Verified Public Repository File Inventory (Metadata Only — Zero Participant Data Downloaded)

| File(s) | Type | Size (bytes) |
|---|---|---:|
| `AUDITORY_features_{control,dyslexia}.txt` | Within-network connectivity | `178,714` / `222,458` |
| `CO_features_{control,dyslexia}.txt` | Within-network connectivity | `206,654` / `257,940` |
| `DAN_features_{control,dyslexia}.txt` | Within-network connectivity | `128,069` / `159,222` |
| `FP_features_{control,dyslexia}.txt` | Within-network connectivity | `658,560` / `820,958` |
| `SSM_hand_features_{control,dyslexia}.txt` | Within-network connectivity | `946,538` / `1,180,166` |
| `VAN_features_{control,dyslexia}.txt` | Within-network connectivity | `85,807` / `106,755` |
| `VISUAL_features_{control,dyslexia}.txt` | Within-network connectivity | `1,016,156` / `1,266,212` |
| `DAN_CO_auditory_btw_ntw.zip` | Between-network archive (`*_2.txt`) | `10,258,862` |
| `visual_van_ssm_fp_btw_ntw.zip` | Between-network archive (`*_2.txt`) | `25,640,067` |
| `behavioral_data_Sep24.sav` | Anonymized demographic/cognitive SPSS file | `3,783` |
| `Dyslexia_Detection.py`, `nilearn_plot_connectome.py`, `README.md` | Public scripts/docs | `18,877` / `22,957` / `2,098` |

*Note: Exact row counts (`n = 117`: `52` control, `65` dyslexia) are hardcoded in `Dyslexia_Detection.py` and were **not** verified against the `.txt`/`.sav` files because participant data were not downloaded.*

---

## 3. Code-Level Leakage Audit of `Dyslexia_Detection.py` (Read-Only Scientific Review)

Inspecting the authors' public Colab-exported script (`Dyslexia_Detection.py`) identified **four concrete methodological risks** relevant to literature interpretation (note: these are **code-audit findings only**, not claims about any unpublished notebook version):

1. **Full-Dataset Supervised Feature Selection Prior to Splitting:** Both `mutual_info_classif(X, Y.values.ravel())` (threshold `> 0.05`) and `SelectKBest(f_classif, k=115).fit(X_new, Y.values.ravel())` are shown executed on the full `X, Y` arrays rather than fitted strictly inside training folds after `train_test_split(...)` — a classic feature-selection leakage risk (Kapoor & Narayanan, 2023).
2. **Single Fixed `80/20` Split:** `train_test_split(..., test_size=0.20, random_state=6, stratify=Y)` yields a single `~24`-participant test split with high sampling variance instead of repeated/nested participant-level cross-validation.
3. **Positional Label Assignment:** Labels are constructed via `control_list = range(0, 52)` and `dyslexia_list = range(52, 117)` using row order (`df.index`) rather than verified participant identifiers.
4. **Incomplete Permutation Control:** The `1,000`-iteration permutation loop shuffles `Y_train` and refits `RandomForestClassifier` without repeating supervised feature selection inside each permutation. If features were pre-selected using full `Y`, the resulting null distribution is anti-conservative.

*Implication for our paper:* Even if author permission is later granted, Taran et al. (2024) should **never** have its published accuracy treated as equivalent to nested-CV benchmarks; any future secondary analysis must fit all filtering, scaling, and supervised feature selection strictly inside training folds and verify participant alignment against `behavioral_data_Sep24.sav`.

---

## 4. Protected Assets & Next Step

- **Frozen `ETDD70` checksums (`verify-etdd70`):** **`6 / 6` match unchanged** (no experiments rerun, no outputs modified).
- **Existing Final Submission Package:** `FINAL_RESEARCH_PAPER.md`, `FINAL_RESULTS_SUMMARY.md`, `FINAL_PRESENTATION.md`, `REPRODUCIBILITY_AND_SUBMISSION_CHECKLIST.md`, and `README.md` (pushed at `1f59450`) remain **100% intact and recoverable**.
- **No `ds003126` jobs started; no restricted data downloaded or pushed.**
- **To unblock Taran in the future:** Send the existing draft permission email in [DATASET_LICENSE_AUDIT.md](DATASET_LICENSE_AUDIT.md) to the corresponding author and wait for written reuse confirmation before downloading `.txt`/`.zip`/`.sav` files.
