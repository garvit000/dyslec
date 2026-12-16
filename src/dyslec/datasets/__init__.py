"""Dataset management, registry, download planning, manifests, and validation interfaces."""

from dyslec.datasets.downloader import (
    DownloadPlan,
    build_download_plan,
    compute_file_checksum,
    download_file_resumable,
    verify_file_checksum,
)
from dyslec.datasets.manifest import (
    MANIFEST_COLUMNS,
    ParticipantManifestRecord,
    build_manifest_dataframe,
    save_manifest_csv,
    summarize_modality_availability,
)
from dyslec.datasets.registry import DatasetRegistry
from dyslec.datasets.validator import (
    DatasetValidationResult,
    check_bids_structure,
    check_forbidden_features,
    check_modality_availability,
    check_taran_connectivity_structure,
    validate_participant_table,
)

__all__ = [
    "DatasetRegistry",
    "DatasetValidationResult",
    "DownloadPlan",
    "MANIFEST_COLUMNS",
    "ParticipantManifestRecord",
    "build_download_plan",
    "build_manifest_dataframe",
    "check_bids_structure",
    "check_forbidden_features",
    "check_modality_availability",
    "check_taran_connectivity_structure",
    "save_manifest_csv",
    "summarize_modality_availability",
    "validate_participant_table",
    "verify_file_checksum",
]
