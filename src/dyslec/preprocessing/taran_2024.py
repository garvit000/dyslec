"""Guarded preprocessing interface for Taran et al. (2024) resting-state connectivity."""

from __future__ import annotations

from typing import Any

from dyslec.preprocessing.base import BasePreprocessor


class Taran2024Preprocessor(BasePreprocessor):
    """Preserves the architectural boundary for Taran et al. (2024) while blocked."""

    def run(self) -> dict[str, Any]:
        raise PermissionError(
            "Dataset 'taran_2024' is BLOCKED_PENDING_PERMISSION. "
            "Do not download, preprocess, or train on this dataset until author "
            "data-use permissions are explicitly clarified."
        )
