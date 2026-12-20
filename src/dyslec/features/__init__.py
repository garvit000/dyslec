"""Participant-level feature extraction modules."""

from dyslec.features.etdd70 import ETDD70FeatureExtractor
from dyslec.features.mri_roi_masker import extract_masked_roi_timeseries, extract_volumetric_gm_roi_summaries
from dyslec.features.mri_schemas import (
    COMBINED_METADATA_COLUMNS,
    FMRI_METADATA_COLUMNS,
    REAL_PROVENANCE_TAG,
    SMRI_METADATA_COLUMNS,
    SYNTHETIC_PROVENANCE_TAG,
    MRISchemaValidationResult,
    combine_smri_and_fmri_tables,
    validate_label_table,
    validate_mri_feature_table,
)
from dyslec.features.mri_structural import (
    EXPECTED_FREESURFER_STATS_FILES,
    ETIVResidualizer,
    StructuralMRIFeatureExtractor,
    parse_aparc_stats_file,
    parse_aseg_stats_file,
)
from dyslec.features.mri_task_fmri import (
    HAS_NILEARN,
    TaskFMRIFeatureExtractor,
    aggregate_valid_runs_fixed_effects,
    build_validated_design_matrix,
    fit_roi_glm_and_contrast,
    select_and_validate_confounds,
)

__all__ = [
    "COMBINED_METADATA_COLUMNS",
    "ETDD70FeatureExtractor",
    "ETIVResidualizer",
    "EXPECTED_FREESURFER_STATS_FILES",
    "FMRI_METADATA_COLUMNS",
    "HAS_NILEARN",
    "MRISchemaValidationResult",
    "REAL_PROVENANCE_TAG",
    "SMRI_METADATA_COLUMNS",
    "SYNTHETIC_PROVENANCE_TAG",
    "StructuralMRIFeatureExtractor",
    "TaskFMRIFeatureExtractor",
    "aggregate_valid_runs_fixed_effects",
    "build_validated_design_matrix",
    "combine_smri_and_fmri_tables",
    "extract_masked_roi_timeseries",
    "extract_volumetric_gm_roi_summaries",
    "fit_roi_glm_and_contrast",
    "parse_aparc_stats_file",
    "parse_aseg_stats_file",
    "select_and_validate_confounds",
    "validate_label_table",
    "validate_mri_feature_table",
]
