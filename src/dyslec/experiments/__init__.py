"""Experiment orchestration, participant-level splitting, and run tracking."""

from dyslec.experiments.splits import ParticipantSplitManager
from dyslec.experiments.tracker import ExperimentTracker, validate_manifest

__all__ = [
    "ExperimentTracker",
    "ParticipantSplitManager",
    "validate_manifest",
]
