"""Unit tests for DatasetRegistry and participant-table validation."""

import pandas as pd

from dyslec.datasets import (
    DatasetRegistry,
    check_forbidden_features,
    validate_participant_table,
)


def test_registry_lists_active_datasets():
    registry = DatasetRegistry("configs/datasets")
    assert registry.list_ids() == ["ds003126", "etdd70", "taran_2024"]
    summary = registry.summary_table()
    assert len(summary) == 3
    assert set(summary["verification_status"]) == {
        "verified",
        "blocked_pending_author_clarification",
    }


def test_validate_participant_table_detects_repeated_measures():
    df = pd.DataFrame({
        "subject_id": ["S1", "S1", "S2", "S2", "S3"],
        "label": ["dyslexic", "dyslexic", "control", "control", "control"],
        "feat1": [0.1, 0.2, 0.3, 0.4, 0.5],
    })
    res = validate_participant_table(df, "subject_id", "label", required_columns=["feat1"])
    assert res.is_valid is True
    assert res.n_rows == 5
    assert res.n_participants == 3
    assert res.class_counts == {"control": 2, "dyslexic": 1}
    assert len(res.warnings) == 1


def test_validate_participant_table_rejects_inconsistent_labels():
    df = pd.DataFrame({
        "subject_id": ["S1", "S1", "S2"],
        "label": [0, 1, 0],
    })
    res = validate_participant_table(df, "subject_id", "label")
    assert res.is_valid is False
    assert any("Inconsistent target labels" in err for err in res.errors)


def test_check_forbidden_features_catches_identifiers():
    cols = ["SubjectID", "VideoID", "fixation_duration", "age"]
    flagged = check_forbidden_features(cols, forbidden_columns=["subjectid", "videoid"])
    assert flagged == ["SubjectID", "VideoID"]
