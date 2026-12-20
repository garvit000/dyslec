# ds003126 Offline Synthetic Software Validation Report (Prompt 9C)

**Fixture Module:** [synthetic_mri.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/tests/fixtures/synthetic_mri.py) (`SYNTHETIC_FIXTURE_SEED = 90210`)  
**Test Suite:** [test_mri_offline_pipeline.py](file:///C:/Users/Alankriti%20Rastogi/Desktop/dyslexia/dyslec/tests/unit/test_mri_offline_pipeline.py)  
**Provenance Tag:** `SYNTHETIC_TEST_ONLY` (ephemeral pytest `tmp_path` only; zero files written to `data/` or `outputs/experiments/`)

> **Important:** Every fixture is stamped `SYNTHETIC_TEST_ONLY`, generated strictly for unit/integration verification of software parsing, QC detection, schema enforcement, rank checks, and leakage-safe fold transformers. **No MRI classification model was trained and no accuracy/ROC-AUC metrics were produced or reported.**

---

## 1. Validated Software Cases (`16 / 16` Prompt Requirements Covered)

1. Valid/invalid FreeSurfer structural feature extraction & exact determinism across repeated seed `90210` runs (`PASS`).
2. Missing FreeSurfer stats (`aseg.stats`) and missing region detection (`PASS`).
3. Non-finite structural thickness, BOLD/design/confound `NaN`, and `+/-Inf` rejection (`PASS`).
4. Invalid participant ID (`INVALID_01` lacking `sub-`) rejection in QC and schemas (`PASS`).
5. Missing BOLD file detection (`MISSING_BOLD_IMAGE`, `PASS`).
6. Missing `_events.tsv` detection without timing fabrication; participant `2/3` run pooling (`PASS`).
7. Malformed events (`INVALID_EVENT_TIMINGS` negative onset / zero duration, `PASS`).
8. Missing confounds (`MISSING_CONFOUNDS`) & excessive motion (`EXCESSIVE_HEAD_MOTION`, `PASS`).
9. Rank-deficient / collinear design matrix detection (`RANK_DEFICIENT_DESIGN_MATRIX`, `PASS`).
10. Invalid contrast weights detection (`INVALID_CONTRAST_DEFINITION`, `PASS`).
11. Duplicate participant row detection in QC & schema validator (`PASS`).
12. Feature column ordering mismatch & missing column detection (`PASS`).
13. Valid `smri`, `task_fmri`, and strict overlapping-ID `combined` merge + forbidden target-column check (`PASS`).
14. QC severity, `INVALID_AFFINE_MATRIX` (`det = 0`), eligibility exclusion, and CSV/JSON/MD report export (`PASS`).
15. `SyntheticDataGuardError` blocking `SYNTHETIC_TEST_ONLY` inside `MRIMLExperimentInterface(allow_synthetic_test_only=False)`, plus fold-local `ETIVResidualizer` invariance to test `eTIV` and `ParticipantSplitManager` CV split generation (`PASS`).
16. Bit-identical fixture reproducibility verified with `pd.testing.assert_frame_equal` (`PASS`).

**Full Project Suite Check (`pytest -q`):** **`57 passed in 95.43s`** (`0` failures, `0` skipped) + `python -m compileall -q src scripts tests` exit `0`.
