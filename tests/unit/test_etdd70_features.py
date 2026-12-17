"""Unit and integration tests for Stage 6A ETDD70 feature extraction and leakage guards."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from dyslec.config import load_experiment_config
from dyslec.experiments import ParticipantSplitManager
from dyslec.features import ETDD70FeatureExtractor


def test_compute_task_features_exact_math():
    # Raw: 2 seconds (2,000,000 us), 4 rows -> 1 zero-encoded blink row (25%)
    raw_df = pd.DataFrame({
        "time": [1_000_000, 1_500_000, 2_000_000, 3_000_000],
        "gaze_x_left": [0.0, 100.0, 200.0, 300.0],
        "gaze_y_left": [0.0, 100.0, 100.0, 100.0],
        "gaze_x_right": [0.0, 102.0, 202.0, 302.0],
        "gaze_y_right": [0.0, 100.0, 100.0, 100.0],
        "pupil_left": [0.0, 4.0, 4.2, 3.8],
        "pupil_right": [0.0, 3.6, 3.8, 3.4],
    })
    fix_df = pd.DataFrame({
        "duration_ms": [100.0, 200.0, 300.0, 400.0],
        "disp_x": [0.5, 0.5, 1.0, 1.0],
        "disp_y": [0.2, 0.4, 0.6, 0.8],
    })
    # 1 of 4 saccades is backward (end_x - start_x < 0)
    sac_df = pd.DataFrame({
        "duration_ms": [30.0, 40.0, 50.0, 60.0],
        "start_x": [100.0, 200.0, 300.0, 350.0],
        "end_x": [200.0, 300.0, 350.0, 250.0],
        "ampl": [100.0, 100.0, 50.0, 100.0],
        "avg_vel": [200.0, 200.0, 100.0, 150.0],
        "peak_vel": [400.0, 400.0, 200.0, 300.0],
    })
    # 2 subline AOIs + 1 line AOI (must NOT double-count line AOI into subline means)
    met_df = pd.DataFrame({
        "dwell_time_trial": [5000.0, 5000.0, 5000.0],
        "n_fix_trial": [4, 4, 4],
        "sum_fix_dur_trial": [1000.0, 1000.0, 1000.0],
        "mean_fix_dur_trial": [250.0, 250.0, 250.0],
        "n_sacc_trial": [4, 4, 4],
        "mean_sacc_dur_trial": [45.0, 45.0, 45.0],
        "mean_sacc_ampl_trial": [87.5, 87.5, 87.5],
        "ratio_progress_regress_trial": [3.0, 3.0, 3.0],
        "n_regress_trial": [1, 1, 1],
        "n_within_line_regress_trial": [1, 1, 1],
        "n_between_line_regress_trial": [0, 0, 0],
        "aoi_kind": ["subline", "subline", "line"],
        "dwell_time_aoi": [200.0, 400.0, 1000.0],
        "first_fix_dur_aoi": [150.0, np.nan, 150.0],
        "dwell_time_first_visit_aoi": [200.0, 300.0, 800.0],
        "dwell_time_rereading_aoi": [0.0, 100.0, 200.0],
        "n_revisits_aoi": [0.0, 1.0, 1.0],
        "skipped_aoi": [0.0, 0.0, 0.0],
    })

    primary, qc_p = ETDD70FeatureExtractor.compute_task_features_for_subject(
        prefix="T1", n_subline_aois=10, raw_df=raw_df, fix_df=fix_df, sac_df=sac_df, met_df=met_df
    )
    assert primary["T1_fix_rate_hz"] == pytest.approx(2.0)  # 4 fixations / 2.0 sec
    assert primary["T1_median_fix_dur_ms"] == pytest.approx(250.0)
    assert primary["T1_backward_sacc_prop"] == pytest.approx(0.25)
    assert primary["T1_subline_mean_dwell_ms"] == pytest.approx(300.0)  # (200+400)/2, NOT including 1000
    assert primary["T1_line_mean_dwell_ms"] == pytest.approx(1000.0)
    assert primary["T1_subline_mean_first_fix_dur_ms"] == pytest.approx(150.0)  # preserves NaN skip
    assert primary["T1_reading_speed_aoi_per_sec"] == pytest.approx(2.0)  # 10 AOIs / 5.0 sec

    assert qc_p["T1_qc_zero_gaze_both_pct"] == pytest.approx(25.0)
    assert qc_p["T1_qc_valid_pupil_pct"] == pytest.approx(75.0)
    assert qc_p["T1_pupil_left_valid_mean"] == pytest.approx(4.0)


def test_feature_extractor_pipeline_synthetic_end_to_end(tmp_path):
    proc_dir = tmp_path / "processed"
    feat_dir = tmp_path / "features"
    rep_dir = tmp_path / "reports"
    manifest_path = tmp_path / "manifest.csv"

    subjects = ["101", "102", "103", "104", "105", "106", "107", "108", "109", "110"]
    pd.DataFrame({
        "subject_id": subjects,
        "original_label": ["dyslexic" if i % 2 == 0 else "non-dyslexic" for i in range(10)],
        "mapped_label": [1 if i % 2 == 0 else 0 for i in range(10)],
        "inclusion_status": ["included"] * 10,
    }).to_csv(manifest_path, index=False)

    tasks_cfg = {
        "T1_Syllables": {"prefix": "T1", "n_subline_aois": 90},
        "T4_Meaningful_Text": {"prefix": "T4", "n_subline_aois": 100},
        "T5_Pseudo_Text": {"prefix": "T5", "n_subline_aois": 102},
    }
    for task in tasks_cfg:
        tdir = proc_dir / task
        tdir.mkdir(parents=True)
        raw_rows, fix_rows, sac_rows, met_rows = [], [], [], []
        for idx, sid in enumerate(subjects):
            raw_rows.extend([
                {"subject_id": sid, "time": 1_000_000, "gaze_x_left": 100.0, "gaze_y_left": 100.0, "gaze_x_right": 100.0, "gaze_y_right": 100.0, "pupil_left": 4.0, "pupil_right": 4.0},
                {"subject_id": sid, "time": 3_000_000 + idx * 1000, "gaze_x_left": 200.0, "gaze_y_left": 100.0, "gaze_x_right": 200.0, "gaze_y_right": 100.0, "pupil_left": 4.1, "pupil_right": 4.1},
            ])
            fix_rows.extend([
                {"subject_id": sid, "duration_ms": 200.0 + idx * 5, "disp_x": 0.5, "disp_y": 0.5},
                {"subject_id": sid, "duration_ms": 250.0 + idx * 5, "disp_x": 0.6, "disp_y": 0.4},
            ])
            sac_rows.extend([
                {"subject_id": sid, "duration_ms": 30.0, "start_x": 100.0, "end_x": 200.0, "ampl": 100.0, "avg_vel": 200.0, "peak_vel": 300.0},
                {"subject_id": sid, "duration_ms": 35.0, "start_x": 200.0, "end_x": 150.0, "ampl": 50.0, "avg_vel": 150.0, "peak_vel": 250.0},
            ])
            met_rows.extend([
                {"subject_id": sid, "dwell_time_trial": 5000.0 + idx * 100, "n_fix_trial": 20 + idx, "sum_fix_dur_trial": 4000.0, "mean_fix_dur_trial": 225.0 + idx * 5, "n_sacc_trial": 19 + idx, "mean_sacc_dur_trial": 32.5, "mean_sacc_ampl_trial": 75.0, "ratio_progress_regress_trial": 2.5, "n_regress_trial": 4, "n_within_line_regress_trial": 3, "n_between_line_regress_trial": 1, "aoi_kind": "subline", "dwell_time_aoi": 250.0, "first_fix_dur_aoi": 200.0, "dwell_time_first_visit_aoi": 220.0, "dwell_time_rereading_aoi": 30.0, "n_revisits_aoi": 0.2, "skipped_aoi": 0.1},
                {"subject_id": sid, "dwell_time_trial": 5000.0 + idx * 100, "n_fix_trial": 20 + idx, "sum_fix_dur_trial": 4000.0, "mean_fix_dur_trial": 225.0 + idx * 5, "n_sacc_trial": 19 + idx, "mean_sacc_dur_trial": 32.5, "mean_sacc_ampl_trial": 75.0, "ratio_progress_regress_trial": 2.5, "n_regress_trial": 4, "n_within_line_regress_trial": 3, "n_between_line_regress_trial": 1, "aoi_kind": "line", "dwell_time_aoi": 900.0, "first_fix_dur_aoi": 200.0, "dwell_time_first_visit_aoi": 800.0, "dwell_time_rereading_aoi": 100.0, "n_revisits_aoi": 0.5, "skipped_aoi": 0.0},
            ])
        pd.DataFrame(raw_rows).to_parquet(tdir / "raw_cleaned.parquet", index=False)
        pd.DataFrame(fix_rows).to_parquet(tdir / "fixations_cleaned.parquet", index=False)
        pd.DataFrame(sac_rows).to_parquet(tdir / "saccades_cleaned.parquet", index=False)
        pd.DataFrame(met_rows).to_parquet(tdir / "metrics_cleaned.parquet", index=False)

    cfg = {
        "processed_dir": str(proc_dir),
        "manifest_path": str(manifest_path),
        "output_features_dir": str(feat_dir),
        "output_reports_dir": str(rep_dir),
        "tasks": tasks_cfg,
        "forbidden_columns": ["subject_id", "sid", "class_id", "stimfile", "trialid", "label"],
        "compute_task_contrasts": True,
    }
    summary = ETDD70FeatureExtractor(cfg).run()
    assert summary["n_participants"] == 10
    assert summary["n_features_combined_3task"] == 99
    assert summary["n_features_contrasts"] == 4
    assert summary["n_features_combined_total"] == 103
    assert summary["forbidden_feature_hits"] == []

    # Verify compatibility with ParticipantSplitManager (5x3 nested CV)
    feat_df = pd.read_parquet(feat_dir / "etdd70_features_combined_3task.parquet")
    lbl_df = pd.read_parquet(feat_dir / "etdd70_labels.parquet")
    mgr = ParticipantSplitManager(outer_folds=5, inner_folds=3, random_seed=42)
    outer = mgr.create_outer_splits(
        feat_df.drop(columns=["subject_id"]),
        lbl_df["mapped_label"].to_numpy(),
        feat_df["subject_id"].to_numpy(),
    )
    assert len(outer) == 5


def test_prompt7a_template_config_valid():
    exp = load_experiment_config("configs/experiments/etdd70_prompt7a_template.yaml")
    assert exp.models == [
        "dummy",
        "logistic_regression",
        "svm",
        "random_forest",
        "lightgbm",
        "xgboost",
    ]
    assert exp.primary_metric == "roc_auc"
