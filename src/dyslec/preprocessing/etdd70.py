"""ETDD70 eye-tracking preprocessing and quality control (Stages 5A & 5B)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from dyslec.datasets import (
    ParticipantManifestRecord,
    build_manifest_dataframe,
    save_manifest_csv,
)
from dyslec.logging_utils import setup_logger
from dyslec.preprocessing.base import BasePreprocessor

APPLEDOUBLE_MAGIC = b"\x00\x05\x16\x07"
FILE_TYPES = ("raw", "fixations", "saccades", "metrics")


def is_appledouble_artifact(path: Path) -> bool:
    """Return True if path is a macOS AppleDouble (._*) metadata artifact."""
    if not path.name.startswith("._"):
        return False
    try:
        return path.read_bytes()[:4] == APPLEDOUBLE_MAGIC
    except OSError:
        return True


class ETDD70Preprocessor(BasePreprocessor):
    """Configuration-driven QC and cleaning pipeline for ETDD70 eye-tracking data."""

    def __init__(self, config: dict[str, Any], status_path: str | Path | None = None) -> None:
        qc_dir = Path(config["qc_output_dir"])
        super().__init__(
            config=config,
            status_path=status_path or (qc_dir / "processing_status.json"),
        )
        self.logger = setup_logger(
            "dyslec.preprocessing.etdd70",
            log_file=qc_dir / "etdd70_preprocessing.log",
        )

    def audit_appledouble_artifacts(self, raw_dir: Path) -> dict[str, int]:
        """Verify and count macOS AppleDouble metadata files without modifying raw data."""
        dot_files = [p for p in raw_dir.rglob("*") if p.is_file() and p.name.startswith("._")]
        verified_magic = sum(1 for p in dot_files if is_appledouble_artifact(p))
        return {
            "appledouble_files_found": len(dot_files),
            "appledouble_magic_verified": verified_magic,
        }

    def _inspect_dataframe(self, df: pd.DataFrame, file_type: str) -> dict[str, Any]:
        """Run missing-value, duplicate, and domain validity checks without dropping outliers."""
        n_rows = len(df)
        n_dup = int(df.duplicated().sum())
        null_cells = int(df.isna().sum().sum())
        invalid_count = 0
        extra: dict[str, Any] = {}

        if file_type == "raw":
            gaze_cols = [c for c in ("gaze_x_left", "gaze_y_left", "gaze_x_right", "gaze_y_right") if c in df.columns]
            missing_gaze_pct = (
                float(df[gaze_cols].isna().any(axis=1).mean() * 100.0) if (gaze_cols and n_rows > 0) else 0.0
            )
            # ETDD70 encodes blinks/tracking loss as 0.0 coordinates rather than NaN
            zero_both_pct = 0.0
            if len(gaze_cols) == 4 and n_rows > 0:
                zero_both_mask = (
                    (df["gaze_x_left"] == 0)
                    & (df["gaze_y_left"] == 0)
                    & (df["gaze_x_right"] == 0)
                    & (df["gaze_y_right"] == 0)
                )
                zero_both_pct = float(zero_both_mask.mean() * 100.0)
            non_monotonic = int((df["time"].diff().dropna() <= 0).sum()) if "time" in df.columns else 0
            pupil_cols = [c for c in ("pupil_left", "pupil_right") if c in df.columns]
            neg_pupil = int((df[pupil_cols] < 0).any(axis=1).sum()) if pupil_cols else 0
            invalid_count = non_monotonic + neg_pupil
            extra["missing_gaze_pct"] = round(missing_gaze_pct, 4)
            extra["zero_gaze_both_pct"] = round(zero_both_pct, 4)
            extra["non_monotonic_timestamps"] = non_monotonic
            extra["negative_pupil_rows"] = neg_pupil
        elif file_type in {"fixations", "saccades"}:
            if "duration_ms" in df.columns:
                invalid_count = int((df["duration_ms"] < 0).sum())
            extra["negative_duration_rows"] = invalid_count
        elif file_type == "metrics":
            dur_cols = [c for c in df.columns if "dur" in c or "dwell_time" in c]
            invalid_count = int((df[dur_cols] < 0).any(axis=1).sum()) if dur_cols else 0
            extra["negative_metric_rows"] = invalid_count

        return {
            "n_rows": n_rows,
            "n_duplicates": n_dup,
            "null_cells": null_cells,
            "invalid_rows": invalid_count,
            **extra,
        }

    def run(self) -> dict[str, Any]:
        raw_dir = Path(self.config["raw_data_dir"])
        labels_csv = Path(self.config["labels_csv"])
        processed_dir = Path(self.config["processed_dir"])
        qc_dir = Path(self.config["qc_output_dir"])
        manifest_path = Path(self.config["manifest_path"])

        processed_dir.mkdir(parents=True, exist_ok=True)
        qc_dir.mkdir(parents=True, exist_ok=True)

        artifact_audit = self.audit_appledouble_artifacts(raw_dir)
        self.logger.info("AppleDouble audit: %s", artifact_audit)

        # Index real CSVs only (exclude ._* metadata files)
        all_real_csvs = {
            p.name: p
            for p in raw_dir.rglob("*.csv")
            if p.is_file() and not p.name.startswith("._")
        }

        labels_df = pd.read_csv(labels_csv)
        tasks: list[str] = list(self.config["tasks"])
        qc_thresh = self.config.get("qc_thresholds", {})
        max_missing_gaze = float(qc_thresh.get("max_raw_missing_gaze_pct", 50.0))

        # Collect cleaned records separately by task & file_type (preserving task distinction)
        task_buckets: dict[tuple[str, str], list[pd.DataFrame]] = {
            (task, ftype): [] for task in tasks for ftype in FILE_TYPES
        }
        missingness_rows: list[dict[str, Any]] = []
        participant_qc_rows: list[dict[str, Any]] = []
        manifest_records: list[ParticipantManifestRecord] = []

        for _, row in labels_df.iterrows():
            sid = str(row["subject_id"])
            orig_lbl = str(row["label"])
            mapped_lbl = 1 if orig_lbl == "dyslexic" else 0
            subj_prefix = f"Subject_{sid}_"

            tasks_ok = 0
            max_gaze_missing_seen = 0.0
            total_dups = 0
            total_invalid = 0
            exclusion_reasons: list[str] = []

            for task in tasks:
                task_complete = True
                for ftype in FILE_TYPES:
                    fname = f"{subj_prefix}{task}_{ftype}.csv"
                    fpath = all_real_csvs.get(fname)
                    if fpath is None:
                        task_complete = False
                        exclusion_reasons.append(f"missing_{task}_{ftype}")
                        missingness_rows.append({
                            "subject_id": sid,
                            "task_id": task,
                            "file_type": ftype,
                            "file_present": False,
                            "n_rows": 0,
                            "null_cells": 0,
                            "n_duplicates": 0,
                            "invalid_rows": 0,
                            "missing_gaze_pct": None,
                        })
                        continue

                    df = pd.read_csv(fpath)
                    stats = self._inspect_dataframe(df, ftype)
                    total_dups += stats["n_duplicates"]
                    total_invalid += stats["invalid_rows"]
                    if ftype == "raw":
                        max_gaze_missing_seen = max(max_gaze_missing_seen, stats.get("missing_gaze_pct", 0.0))

                    missingness_rows.append({
                        "subject_id": sid,
                        "task_id": task,
                        "file_type": ftype,
                        "file_present": True,
                        **{k: v for k, v in stats.items() if k in {"n_rows", "null_cells", "n_duplicates", "invalid_rows", "missing_gaze_pct"}},
                    })

                    # Exact row deduplication only if exact duplicates exist; never drop statistical outliers
                    cleaned = df.drop_duplicates().copy() if stats["n_duplicates"] > 0 else df.copy()
                    if "subject_id" not in cleaned.columns:
                        cleaned.insert(0, "subject_id", sid)
                    if "task" not in cleaned.columns:
                        cleaned["task"] = task
                    task_buckets[(task, ftype)].append(cleaned)

                if task_complete:
                    tasks_ok += 1

            if tasks_ok < int(qc_thresh.get("min_tasks_required", 3)):
                exclusion_reasons.append("incomplete_tasks")
            if max_gaze_missing_seen > max_missing_gaze:
                exclusion_reasons.append(f"high_missing_gaze_{max_gaze_missing_seen:.1f}pct")

            eligible = len(exclusion_reasons) == 0
            qc_status = "pass" if eligible else "fail"
            incl_status = "included" if eligible else "excluded"
            excl_str = ";".join(exclusion_reasons) if exclusion_reasons else None

            participant_qc_rows.append({
                "subject_id": sid,
                "original_label": orig_lbl,
                "tasks_complete": tasks_ok,
                "max_raw_missing_gaze_pct": round(max_gaze_missing_seen, 4),
                "total_exact_duplicates": total_dups,
                "total_invalid_rows": total_invalid,
                "quality_control_status": qc_status,
                "inclusion_status": incl_status,
                "exclusion_reason": excl_str,
            })

            manifest_records.append(
                ParticipantManifestRecord(
                    dataset_id="etdd70",
                    dataset_version="zenodo-17513247",
                    subject_id=sid,
                    original_label=orig_lbl,
                    mapped_label=mapped_lbl,
                    age=None,
                    sex=None,
                    task_id=",".join(tasks),
                    modality="eye_tracking",
                    recording_path=str(processed_dir),
                    availability_status="available" if tasks_ok > 0 else "missing",
                    quality_control_status=qc_status,
                    inclusion_status=incl_status,
                    exclusion_reason=excl_str,
                )
            )
            self.record_status(
                sid,
                status="completed" if eligible else "failed",
                error=excl_str,
                metadata={"tasks_complete": tasks_ok, "max_missing_gaze_pct": max_gaze_missing_seen},
            )

        # Write cleaned per-task tables (preserving task distinction; zero ._ artifacts copied)
        saved_cleaned_files = []
        for (task, ftype), frames in task_buckets.items():
            if not frames:
                continue
            task_dir = processed_dir / task
            task_dir.mkdir(parents=True, exist_ok=True)
            combined = pd.concat(frames, ignore_index=True)
            out_parquet = task_dir / f"{ftype}_cleaned.parquet"
            combined.to_parquet(out_parquet, index=False)
            saved_cleaned_files.append(str(out_parquet))

        miss_df = pd.DataFrame(missingness_rows)
        miss_df.to_csv(qc_dir / "missingness_summary.csv", index=False)

        pqc_df = pd.DataFrame(participant_qc_rows)
        pqc_df.to_csv(qc_dir / "participant_qc_and_exclusions.csv", index=False)

        manifest_df = build_manifest_dataframe(manifest_records)
        save_manifest_csv(manifest_df, manifest_path)

        summary = {
            "dataset_id": "etdd70",
            "n_participants_total": len(labels_df),
            "n_participants_eligible": int((pqc_df["inclusion_status"] == "included").sum()),
            "n_participants_excluded": int((pqc_df["inclusion_status"] == "excluded").sum()),
            "class_counts_eligible": pqc_df[pqc_df["inclusion_status"] == "included"]["original_label"]
            .value_counts()
            .to_dict(),
            "appledouble_audit": artifact_audit,
            "real_csvs_processed": len(all_real_csvs),
            "total_exact_duplicates_found": int(pqc_df["total_exact_duplicates"].sum()),
            "total_invalid_rows_found": int(pqc_df["total_invalid_rows"].sum()),
            "max_raw_missing_gaze_pct_observed": float(pqc_df["max_raw_missing_gaze_pct"].max()),
            "cleaned_parquet_files": saved_cleaned_files,
        }
        with (qc_dir / "qc_summary.json").open("w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2)

        self.logger.info("ETDD70 preprocessing finished: %s", summary)
        return summary
