"""Independent preprocessing, storage safety, and cohort eligibility modules."""

from dyslec.preprocessing.base import BasePreprocessor, ParticipantProcessingState
from dyslec.preprocessing.colab_mri import (
    HISTORICAL_MISSING_EVENT_RUNS,
    assess_mri_storage_budget,
    audit_colab_runtime,
    audit_ds003126_missing_events_and_metadata,
    build_colab_workspace_paths,
    check_container_runtime_feasibility,
    discover_ds003126_dataset,
    record_pilot_manifest,
    run_bids_validator_subprocess,
    select_pilot_participant,
    validate_fmriprep_pilot_outputs,
    validate_freesurfer_license,
    verify_ds003126_checksums,
)
from dyslec.preprocessing.ds003126 import build_ds003126_eligibility_manifests
from dyslec.preprocessing.etdd70 import ETDD70Preprocessor, is_appledouble_artifact
from dyslec.preprocessing.kaggle_mri import (
    BatchSubjectRecord,
    ResumableCohortBatchManager,
    assess_kaggle_storage_budget,
    build_kaggle_workspace_paths,
    run_kaggle_runtime_diagnostics,
    verify_openneuro_confirmation_gate,
)
from dyslec.preprocessing.mri_qc import MRIQCThresholds, MRIQualityController, QCFinding
from dyslec.preprocessing.fmriprep_runner import (
    FMRIPrepSpec,
    PortableFMRIPrepBatchRunner,
    build_fmriprep_command,
    select_eligible_participants,
    verify_fmriprep_subject_outputs,
)
from dyslec.preprocessing.storage import CleanupRecord, StorageManager, StorageSafetyError
from dyslec.preprocessing.taran_2024 import Taran2024Preprocessor

__all__ = [
    "BasePreprocessor",
    "BatchSubjectRecord",
    "CleanupRecord",
    "ETDD70Preprocessor",
    "FMRIPrepSpec",
    "HISTORICAL_MISSING_EVENT_RUNS",
    "MRIQCThresholds",
    "MRIQualityController",
    "ParticipantProcessingState",
    "PortableFMRIPrepBatchRunner",
    "QCFinding",
    "ResumableCohortBatchManager",
    "StorageManager",
    "StorageSafetyError",
    "Taran2024Preprocessor",
    "assess_kaggle_storage_budget",
    "assess_mri_storage_budget",
    "audit_colab_runtime",
    "audit_ds003126_missing_events_and_metadata",
    "build_colab_workspace_paths",
    "build_ds003126_eligibility_manifests",
    "build_fmriprep_command",
    "build_kaggle_workspace_paths",
    "check_container_runtime_feasibility",
    "discover_ds003126_dataset",
    "is_appledouble_artifact",
    "record_pilot_manifest",
    "run_bids_validator_subprocess",
    "run_kaggle_runtime_diagnostics",
    "select_eligible_participants",
    "select_pilot_participant",
    "verify_ds003126_checksums",
    "verify_fmriprep_subject_outputs",
    "verify_openneuro_confirmation_gate",
    "validate_fmriprep_pilot_outputs",
    "validate_freesurfer_license",
]
