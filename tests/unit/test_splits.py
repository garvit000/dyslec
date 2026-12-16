"""Unit tests for participant-level nested cross-validation splits."""

import numpy as np
import pytest

from dyslec.experiments import ParticipantSplitManager


def _make_grouped_data(n_participants: int = 20, rows_per_participant: int = 3):
    rng = np.random.default_rng(42)
    groups = np.repeat([f"P{i:02d}" for i in range(n_participants)], rows_per_participant)
    y_per_p = np.array([i % 2 for i in range(n_participants)])
    y = np.repeat(y_per_p, rows_per_participant)
    X = rng.normal(size=(n_participants * rows_per_participant, 5))
    return X, y, groups


def test_nested_splits_have_zero_participant_overlap(tmp_path):
    X, y, groups = _make_grouped_data(n_participants=20, rows_per_participant=3)
    mgr = ParticipantSplitManager(outer_folds=5, inner_folds=3, random_seed=42)

    outer_folds = mgr.create_outer_splits(X, y, groups)
    assert len(outer_folds) == 5

    for fold in outer_folds:
        assert not (set(fold.train_participants) & set(fold.test_participants))
        inner_folds = mgr.create_inner_splits(
            X[fold.train_indices], y[fold.train_indices], groups[fold.train_indices]
        )
        assert len(inner_folds) == 3
        for inner in inner_folds:
            assert not (set(inner.train_participants) & set(inner.test_participants))
            assert not (set(inner.train_participants) & set(fold.test_participants))

    manifest_path = mgr.save_split_manifest(outer_folds, tmp_path / "splits.json", "etdd70")
    loaded = mgr.load_split_manifest(manifest_path)
    assert loaded["dataset_id"] == "etdd70"
    assert len(loaded["folds"]) == 5


def test_splits_are_deterministic():
    X, y, groups = _make_grouped_data(n_participants=15, rows_per_participant=2)
    mgr1 = ParticipantSplitManager(outer_folds=5, inner_folds=3, random_seed=123)
    mgr2 = ParticipantSplitManager(outer_folds=5, inner_folds=3, random_seed=123)

    folds1 = mgr1.create_outer_splits(X, y, groups)
    folds2 = mgr2.create_outer_splits(X, y, groups)
    for f1, f2 in zip(folds1, folds2):
        assert f1.test_participants == f2.test_participants


def test_verify_no_participant_overlap_raises():
    with pytest.raises(ValueError, match="Participant overlap"):
        ParticipantSplitManager.verify_no_participant_overlap(["P01", "P02"], ["P02", "P03"])
