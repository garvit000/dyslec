"""Deterministic SYNTHETIC_TEST_ONLY offline validation tests for MRI pipeline (Prompt 9C)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from dyslec.experiments import MRIMLExperimentInterface, SyntheticDataGuardError
from dyslec.features import (
    ETIVResidualizer,
    REAL_PROVENANCE_TAG,
    SYNTHETIC_PROVENANCE_TAG,
    StructuralMRIFeatureExtractor,
    TaskFMRIFeatureExtractor,
    combine_smri_and_fmri_tables,
    fit_roi_glm_and_contrast,
    validate_mri_feature_table,
)
from dyslec.preprocessing import MRIQualityController
from tests.fixtures.synthetic_mri import (
    SYNTHETIC_FIXTURE_SEED,
    make_synthetic_labels,
    write_synthetic_freesurfer_stats_dir,
    write_synthetic_task_fmri_run,
)


def test_structural_smri_extraction_qc_missing_nonfinite_and_reproducibility(tmp_path):
    rng1 = np.random.default_rng(SYNTHETIC_FIXTURE_SEED)
    rng2 = np.random.default_rng(SYNTHETIC_FIXTURE_SEED)

    sub_dirs_1 = {
        "sub-SYN001": write_synthetic_freesurfer_stats_dir(tmp_path / "fs1", "sub-SYN001", rng1),
        "sub-SYN002": write_synthetic_freesurfer_stats_dir(
            tmp_path / "fs1", "sub-SYN002", rng1, corrupt_thickness_nan=True
        ),
        "sub-SYN003": write_synthetic_freesurfer_stats_dir(
            tmp_path / "fs1", "sub-SYN003", rng1, omit_aseg=True
        ),
        "sub-SYN004": write_synthetic_freesurfer_stats_dir(
            tmp_path / "fs1", "sub-SYN004", rng1, implausible_thickness=True
        ),
    }
    sub_dirs_2 = {
        "sub-SYN001": write_synthetic_freesurfer_stats_dir(tmp_path / "fs2", "sub-SYN001", rng2),
        "sub-SYN002": write_synthetic_freesurfer_stats_dir(
            tmp_path / "fs2", "sub-SYN002", rng2, corrupt_thickness_nan=True
        ),
        "sub-SYN003": write_synthetic_freesurfer_stats_dir(
            tmp_path / "fs2", "sub-SYN003", rng2, omit_aseg=True
        ),
        "sub-SYN004": write_synthetic_freesurfer_stats_dir(
            tmp_path / "fs2", "sub-SYN004", rng2, implausible_thickness=True
        ),
    }

    qc1 = MRIQualityController()
    ext1 = StructuralMRIFeatureExtractor(qc_controller=qc1, provenance_label=SYNTHETIC_PROVENANCE_TAG)
    out1 = ext1.extract_cohort(sub_dirs_1, allow_synthetic=True)

    ext2 = StructuralMRIFeatureExtractor(provenance_label=SYNTHETIC_PROVENANCE_TAG)
    out2 = ext2.extract_cohort(sub_dirs_2, allow_synthetic=True)

    pd.testing.assert_frame_equal(out1.feature_table, out2.feature_table)
    row_map = out1.feature_table.set_index("subject_id")
    assert bool(row_map.loc["sub-SYN001", "eligible_smri"]) is True
    assert bool(row_map.loc["sub-SYN002", "eligible_smri"]) is False  # non-finite thickness
    assert bool(row_map.loc["sub-SYN003", "eligible_smri"]) is False  # missing aseg.stats
    assert bool(row_map.loc["sub-SYN004", "eligible_smri"]) is False  # implausible 9.5 mm thickness

    codes = out1.qc_summary["counts_by_code"]
    assert codes["NON_FINITE_SMRI_FEATURE"] >= 1
    assert codes["MISSING_FREESURFER_STATS"] >= 1
    assert codes["IMPLAUSIBLE_CORTICAL_THICKNESS"] >= 1


def test_task_fmri_missing_bold_events_confounds_motion_design_contrast_and_reports(tmp_path):
    rng = np.random.default_rng(SYNTHETIC_FIXTURE_SEED)
    qc = MRIQualityController()
    extractor = TaskFMRIFeatureExtractor(
        roi_names=["left_vwfa", "left_ifg", "left_stg"],
        contrasts={"word_gt_base": {"word": 1.0, "baseline": -1.0}},
        tr_sec=2.34,
        qc_controller=qc,
        provenance_label=SYNTHETIC_PROVENANCE_TAG,
    )

    valid_r1 = write_synthetic_task_fmri_run(tmp_path / "r", "sub-SYN010", "run-01", rng)
    valid_r2 = write_synthetic_task_fmri_run(tmp_path / "r", "sub-SYN010", "run-02", rng)
    no_ev = write_synthetic_task_fmri_run(tmp_path / "r", "sub-SYN010", "run-03", rng, omit_events=True)
    mal_ev = write_synthetic_task_fmri_run(tmp_path / "r", "sub-SYN011", "run-01", rng, malformed_events=True)
    no_conf = write_synthetic_task_fmri_run(tmp_path / "r", "sub-SYN011", "run-02", rng, omit_confounds=True)
    hi_mot = write_synthetic_task_fmri_run(tmp_path / "r", "sub-SYN011", "run-03", rng, high_motion=True)
    sing_aff = write_synthetic_task_fmri_run(tmp_path / "r", "sub-SYN012", "run-01", rng, singular_affine=True)
    missing_bold = {
        "run_id": "run-02",
        "bold_path": tmp_path / "does_not_exist.nii.gz",
        "events_path": valid_r1["events_path"],
        "confounds_path": valid_r1["confounds_path"],
    }

    out = extractor.extract_cohort(
        {
            "sub-SYN010": [valid_r1, valid_r2, no_ev],  # 2/3 valid runs pooled
            "sub-SYN011": [mal_ev, no_conf, hi_mot],   # 0 valid runs -> excluded
            "sub-SYN012": [sing_aff, missing_bold],    # singular affine & missing BOLD -> excluded
        },
        allow_synthetic=True,
    )
    tbl = out.feature_table.set_index("subject_id")
    assert int(tbl.loc["sub-SYN010", "n_valid_runs"]) == 2
    assert bool(tbl.loc["sub-SYN010", "eligible_task_fmri"]) is True
    assert int(tbl.loc["sub-SYN011", "n_valid_runs"]) == 0
    assert bool(tbl.loc["sub-SYN011", "eligible_task_fmri"]) is False
    assert bool(tbl.loc["sub-SYN012", "eligible_task_fmri"]) is False

    # Rank-deficient design matrix and invalid contrast checks
    collinear_design = pd.DataFrame({
        "word": [1.0, 0.0, 1.0, 0.0, 1.0],
        "word_copy": [1.0, 0.0, 1.0, 0.0, 1.0],
        "constant": [1.0, 1.0, 1.0, 1.0, 1.0],
    })
    assert qc.check_design_matrix(collinear_design, "sub-SYN999", "run-01") is False
    with pytest.raises(ValueError, match="Invalid contrast"):
        fit_roi_glm_and_contrast(
            roi_timeseries=np.ones((5, 3)),
            design_df=collinear_design,
            contrast_weights={"nonexistent_col": 1.0},
            roi_names=["left_vwfa", "left_ifg", "left_stg"],
            subject_id="sub-SYN999",
            run_id="run-01",
            contrast_name="bad",
            qc=qc,
        )

    # Save machine + human QC reports (full controller includes post-cohort design/contrast checks)
    paths = qc.save_reports(tmp_path / "qc_reports", provenance_label=SYNTHETIC_PROVENANCE_TAG)
    assert paths["csv"].exists() and paths["json"].exists() and paths["markdown"].exists()
    codes = qc.build_summary()["counts_by_code"]
    assert codes["MISSING_EVENTS_FILE"] >= 1
    assert codes["INVALID_EVENT_TIMINGS"] >= 1
    assert codes["MISSING_CONFOUNDS"] >= 1
    assert codes["EXCESSIVE_HEAD_MOTION"] >= 1
    assert codes["INVALID_AFFINE_MATRIX"] >= 1
    assert codes["MISSING_BOLD_IMAGE"] >= 1
    assert codes["RANK_DEFICIENT_DESIGN_MATRIX"] >= 1
    assert codes["INVALID_CONTRAST_DEFINITION"] >= 1


def test_schema_validation_combined_merge_synthetic_rejection_and_fold_local_etiv(tmp_path):
    rng = np.random.default_rng(SYNTHETIC_FIXTURE_SEED)
    sids = [f"sub-SYN{i:03d}" for i in range(1, 13)]
    fs_dirs = {sid: write_synthetic_freesurfer_stats_dir(tmp_path / "fs", sid, rng) for sid in sids}
    smri_out = StructuralMRIFeatureExtractor(provenance_label=SYNTHETIC_PROVENANCE_TAG).extract_cohort(
        fs_dirs, allow_synthetic=True
    )

    # Task-fMRI missing sub-SYN012 (matches N=11 vs N=12 pattern)
    fmri_runs = {
        sid: [write_synthetic_task_fmri_run(tmp_path / "func", sid, "run-01", rng)]
        for sid in sids[:-1]
    }
    fmri_out = TaskFMRIFeatureExtractor(
        roi_names=["left_vwfa", "left_ifg", "left_stg"],
        contrasts={"word_gt_base": {"word": 1.0, "baseline": -1.0}},
        provenance_label=SYNTHETIC_PROVENANCE_TAG,
    ).extract_cohort(fmri_runs, allow_synthetic=True)

    # Combined join keeps strictly overlapping N=11 subjects
    combined_df = combine_smri_and_fmri_tables(smri_out.feature_table, fmri_out.feature_table, allow_synthetic=True)
    assert len(combined_df) == 11
    assert "sub-SYN012" not in set(combined_df["subject_id"])

    # Default schema validator rejects SYNTHETIC_TEST_ONLY
    rejected = validate_mri_feature_table(smri_out.feature_table, "smri", allow_synthetic=False)
    assert rejected.is_valid is False

    # Rejects target leakage, duplicate participant rows, invalid subject_id, wrong column order
    bad_df = smri_out.feature_table.copy()
    bad_df["target_label"] = 0
    assert validate_mri_feature_table(bad_df, "smri", allow_synthetic=True).is_valid is False

    dup_df = pd.concat([smri_out.feature_table, smri_out.feature_table.iloc[[0]]], ignore_index=True)
    assert validate_mri_feature_table(dup_df, "smri", allow_synthetic=True).is_valid is False

    bad_id = smri_out.feature_table.copy()
    bad_id.loc[0, "subject_id"] = "INVALID_01"
    assert validate_mri_feature_table(bad_id, "smri", allow_synthetic=True).is_valid is False

    reordered = smri_out.feature_table[list(reversed(smri_out.feature_table.columns))]
    assert (
        validate_mri_feature_table(
            reordered,
            "smri",
            expected_feature_cols=smri_out.feature_columns,
            allow_synthetic=True,
        ).is_valid
        is False
    )

    # Duplicate/inconsistent subject checks in QC module
    qc_dup = MRIQualityController()
    assert qc_dup.check_duplicate_or_inconsistent_subjects(["sub-01", "sub-01"], ["sub-01"]) is False
    assert qc_dup.build_summary()["counts_by_code"]["DUPLICATE_PARTICIPANT_RECORD"] == 1

    # ML interface blocks SYNTHETIC_TEST_ONLY in default research mode!
    labels_df = make_synthetic_labels(sids)
    iface_strict = MRIMLExperimentInterface(allow_synthetic_test_only=False)
    with pytest.raises(SyntheticDataGuardError):
        iface_strict.prepare_cohort(smri_out.feature_table, labels_df, modality="smri")

    # Test-only mode verifies CV splits + zero overlap + leakage-safe eTIV residualizer
    iface_test = MRIMLExperimentInterface(
        random_seed=42, outer_folds=3, inner_folds=2, allow_synthetic_test_only=True
    )
    cohort = iface_test.prepare_cohort(smri_out.feature_table, labels_df, modality="smri")
    assert cohort.etiv_col_index is not None
    splits = iface_test.generate_cv_splits(cohort)
    assert splits["primary_metric"] == "balanced_accuracy"
    assert len(splits["outer_folds"]) == 3

    pipe = iface_test.build_fold_local_pipeline(
        model_name="logistic_regression",
        etiv_col_index=cohort.etiv_col_index,
        select_k=4,
    )
    assert "etiv" in pipe.named_steps

    # Prove ETIVResidualizer slopes depend ONLY on training rows, never test rows
    X_train = np.array([[1000.0, 2.0], [1500.0, 3.0], [2000.0, 4.0], [2500.0, 5.0]])
    res_a = ETIVResidualizer(etiv_col_index=0).fit(X_train)
    out_test_1 = res_a.transform(np.array([[1200.0, 2.4]]))
    out_test_2 = res_a.transform(np.array([[99999.0, 2.4]]))  # extreme test eTIV does NOT refit slopes
    assert np.allclose(res_a.slopes_[1], 0.002)
    assert out_test_1.shape == (1, 2) and out_test_2.shape == (1, 2)
    assert not np.allclose(out_test_1, out_test_2)  # confirms transform used fixed train slope, no refit

    # Real provenance vs synthetic provenance mix rejected
    real_row = smri_out.feature_table.iloc[[0]].copy()
    real_row["data_provenance"] = REAL_PROVENANCE_TAG
    real_row["subject_id"] = "sub-REAL001"
    mixed = pd.concat([smri_out.feature_table, real_row], ignore_index=True)
    assert validate_mri_feature_table(mixed, "smri", allow_synthetic=True).is_valid is False
