"""Dataset management, registry, and validation interfaces."""

from dyslec.datasets.registry import DatasetRegistry
from dyslec.datasets.validator import (
    DatasetValidationResult,
    check_forbidden_features,
    validate_participant_table,
)

__all__ = [
    "DatasetRegistry",
    "DatasetValidationResult",
    "check_forbidden_features",
    "validate_participant_table",
]
