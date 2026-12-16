"""Participant-level nested cross-validation and split manifest persistence."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold


@dataclass
class SplitFold:
    """Indices and participant IDs for a single train/test fold."""

    fold_index: int
    train_indices: np.ndarray
    test_indices: np.ndarray
    train_participants: list[str]
    test_participants: list[str]


class ParticipantSplitManager:
    """Manages deterministic participant-grouped outer and inner CV splits."""

    def __init__(
        self,
        outer_folds: int = 5,
        inner_folds: int = 3,
        random_seed: int = 42,
    ) -> None:
        if outer_folds < 2 or inner_folds < 2:
            raise ValueError("outer_folds and inner_folds must each be >= 2.")
        self.outer_folds = outer_folds
        self.inner_folds = inner_folds
        self.random_seed = random_seed

    @staticmethod
    def verify_no_participant_overlap(
        train_groups: np.ndarray | list[Any],
        test_groups: np.ndarray | list[Any],
    ) -> None:
        """Raise ValueError if any participant ID appears in both train and test splits."""
        overlap = set(map(str, train_groups)) & set(map(str, test_groups))
        if overlap:
            raise ValueError(
                f"Participant overlap detected between train and test splits: {sorted(overlap)}"
            )

    def create_outer_splits(
        self,
        X: Any,
        y: np.ndarray | list[Any],
        groups: np.ndarray | list[Any],
    ) -> list[SplitFold]:
        """Generate participant-level stratified outer cross-validation folds."""
        return self._create_splits(X=X, y=y, groups=groups, n_splits=self.outer_folds)

    def create_inner_splits(
        self,
        X_train: Any,
        y_train: np.ndarray | list[Any],
        groups_train: np.ndarray | list[Any],
    ) -> list[SplitFold]:
        """Generate participant-level stratified inner CV folds inside a training fold."""
        return self._create_splits(
            X=X_train, y=y_train, groups=groups_train, n_splits=self.inner_folds
        )

    def _create_splits(
        self,
        X: Any,
        y: np.ndarray | list[Any],
        groups: np.ndarray | list[Any],
        n_splits: int,
    ) -> list[SplitFold]:
        groups_arr = np.asarray(groups)
        unique_participants = np.unique(groups_arr)
        if len(unique_participants) < n_splits:
            raise ValueError(
                f"Cannot create {n_splits} folds with only {len(unique_participants)} unique participants."
            )

        cv = StratifiedGroupKFold(
            n_splits=n_splits,
            shuffle=True,
            random_state=self.random_seed,
        )
        folds: list[SplitFold] = []
        for fold_idx, (train_idx, test_idx) in enumerate(cv.split(X, y, groups_arr)):
            train_p = groups_arr[train_idx]
            test_p = groups_arr[test_idx]
            self.verify_no_participant_overlap(train_p, test_p)
            folds.append(
                SplitFold(
                    fold_index=fold_idx,
                    train_indices=train_idx,
                    test_indices=test_idx,
                    train_participants=sorted({str(p) for p in train_p}),
                    test_participants=sorted({str(p) for p in test_p}),
                )
            )
        return folds

    def save_split_manifest(
        self,
        folds: list[SplitFold],
        output_path: str | Path,
        dataset_id: str,
    ) -> Path:
        """Persist participant IDs per fold to JSON for reproducibility."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "dataset_id": dataset_id,
            "outer_folds": self.outer_folds,
            "inner_folds": self.inner_folds,
            "random_seed": self.random_seed,
            "folds": [
                {
                    "fold_index": f.fold_index,
                    "n_train_rows": int(len(f.train_indices)),
                    "n_test_rows": int(len(f.test_indices)),
                    "train_participants": f.train_participants,
                    "test_participants": f.test_participants,
                }
                for f in folds
            ],
        }
        with path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        return path

    @staticmethod
    def load_split_manifest(path: str | Path) -> dict[str, Any]:
        """Load a previously saved participant split manifest."""
        with Path(path).open("r", encoding="utf-8") as fh:
            return json.load(fh)
