"""Experiment orchestration, participant-level splitting, and run tracking."""

from dyslec.experiments.etdd70_runner import ETDD70TrainingRunner, verify_etdd70_cohort
from dyslec.experiments.metrics import compute_binary_classification_metrics, get_inner_scoring_dict
from dyslec.experiments.models import CorrelationThresholdFilter, build_model_spec, create_inner_search
from dyslec.experiments.mri_interface import (
    MRIMLExperimentInterface,
    PreparedMRICohort,
    SyntheticDataGuardError,
)
from dyslec.experiments.splits import ParticipantSplitManager
from dyslec.experiments.tracker import ExperimentTracker, validate_manifest

__all__ = [
    "CorrelationThresholdFilter",
    "ETDD70TrainingRunner",
    "ExperimentTracker",
    "MRIMLExperimentInterface",
    "ParticipantSplitManager",
    "PreparedMRICohort",
    "SyntheticDataGuardError",
    "build_model_spec",
    "compute_binary_classification_metrics",
    "create_inner_search",
    "get_inner_scoring_dict",
    "validate_manifest",
    "verify_etdd70_cohort",
]
