"""Participant-level feature extraction and leakage auditing for ETDD70."""

from __future__ import annotations

import json
import time
import tracemalloc
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from dyslec.datasets import check_forbidden_features
from dyslec.logging_utils import setup_logger


def _safe_mean(series: pd.Series) -> float:
    valid = pd.to_numeric(series, errors="coerce").dropna()
    return float(valid.mean()) if not valid.empty else np.nan


def _safe_std(series: pd.Series) -> float:
    valid = pd.to_numeric(series, errors="coerce").dropna()
    return float(valid.std(ddof=1)) if len(valid) > 1 else np.nan


def _safe_median(series: pd.Series) -> float:
    valid = pd.to_numeric(series, errors="coerce").dropna()
    return float(valid.median()) if not valid.empty else np.nan


def _safe_quantile(series: pd.Series, q: float) -> float:
    valid = pd.to_numeric(series, errors="coerce").dropna()
    return float(valid.quantile(q)) if not valid.empty else np.nan


class ETDD70FeatureExtractor:
    """Extracts leak-free, participant-level eye-tracking features from cleaned ETDD70 Parquets."""

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config
        self.reports_dir = Path(config["output_reports_dir"])
        self.features_dir = Path(config["output_features_dir"])
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.features_dir.mkdir(parents=True, exist_ok=True)
        self.logger = setup_logger(
            "dyslec.features.etdd70",
            log_file=self.reports_dir / "etdd70_feature_extraction.log",
        )

    @staticmethod
    def compute_task_features_for_subject(
        prefix: str,
        n_subline_aois: int,
        raw_df: pd.DataFrame,
        fix_df: pd.DataFrame,
        sac_df: pd.DataFrame,
        met_df: pd.DataFrame,
    ) -> tuple[dict[str, float], dict[str, float]]:
        """Compute deterministic primary features and separate QC/pupil metrics for one subject-task."""
        # Trial-level author metrics (verified constant across rows for a given subject-task)
        trial_row = met_df.iloc[0]
        dwell_trial_ms = float(trial_row["dwell_time_trial"])
        n_fix_trial = float(trial_row["n_fix_trial"])
        sum_fix_dur_ms = float(trial_row["sum_fix_dur_trial"])
        mean_fix_dur_ms = float(trial_row["mean_fix_dur_trial"])
        n_sacc_trial = float(trial_row["n_sacc_trial"])
        mean_sacc_dur_ms = float(trial_row["mean_sacc_dur_trial"])
        mean_sacc_ampl_px = float(trial_row["mean_sacc_ampl_trial"])
        ratio_prog_reg = float(trial_row["ratio_progress_regress_trial"])
        n_regress_trial = float(trial_row["n_regress_trial"])
        n_within_reg = float(trial_row["n_within_line_regress_trial"])
        n_between_reg = float(trial_row["n_between_line_regress_trial"])

        # Raw recording duration in seconds (timestamps are in microseconds)
        if not raw_df.empty and "time" in raw_df.columns:
            rec_dur_sec = float((raw_df["time"].max() - raw_df["time"].min()) / 1_000_000.0)
        else:
            rec_dur_sec = np.nan

        fix_rate_hz = (
            float(n_fix_trial / rec_dur_sec)
            if (np.isfinite(rec_dur_sec) and rec_dur_sec > 0)
            else np.nan
        )

        # Fixation distribution features
        fix_dur = fix_df["duration_ms"] if not fix_df.empty else pd.Series(dtype=float)
        disp_x = fix_df["disp_x"] if ("disp_x" in fix_df.columns and not fix_df.empty) else pd.Series(dtype=float)
        disp_y = fix_df["disp_y"] if ("disp_y" in fix_df.columns and not fix_df.empty) else pd.Series(dtype=float)

        # Saccade kinematics & signed direction (end_x - start_x < 0 indicates backward/regressive)
        if not sac_df.empty:
            backward_prop = float(((sac_df["end_x"] - sac_df["start_x"]) < 0).mean())
        else:
            backward_prop = np.nan

        # Separate subline (word/syllable) vs line AOIs to avoid overlapping double-counting
        sub_df = met_df[met_df["aoi_kind"] == "subline"] if "aoi_kind" in met_df.columns else met_df
        line_df = met_df[met_df["aoi_kind"] == "line"] if "aoi_kind" in met_df.columns else pd.DataFrame()

        reading_speed_aoi_per_sec = (
            float(n_subline_aois / (dwell_trial_ms / 1000.0))
            if (np.isfinite(dwell_trial_ms) and dwell_trial_ms > 0)
            else np.nan
        )

        primary: dict[str, float] = {
            # Category A: Fixation (9)
            f"{prefix}_n_fix_trial": n_fix_trial,
            f"{prefix}_sum_fix_dur_ms": sum_fix_dur_ms,
            f"{prefix}_mean_fix_dur_ms": mean_fix_dur_ms,
            f"{prefix}_median_fix_dur_ms": _safe_median(fix_dur),
            f"{prefix}_std_fix_dur_ms": _safe_std(fix_dur),
            f"{prefix}_q90_fix_dur_ms": _safe_quantile(fix_dur, 0.90),
            f"{prefix}_fix_rate_hz": fix_rate_hz,
            f"{prefix}_mean_fix_disp_x": _safe_mean(disp_x),
            f"{prefix}_mean_fix_disp_y": _safe_mean(disp_y),
            # Category B: Saccade (10)
            f"{prefix}_n_sacc_trial": n_sacc_trial,
            f"{prefix}_mean_sacc_dur_ms": mean_sacc_dur_ms,
            f"{prefix}_median_sacc_dur_ms": _safe_median(sac_df["duration_ms"]) if not sac_df.empty else np.nan,
            f"{prefix}_mean_sacc_ampl_px": mean_sacc_ampl_px,
            f"{prefix}_median_sacc_ampl_px": _safe_median(sac_df["ampl"]) if not sac_df.empty else np.nan,
            f"{prefix}_std_sacc_ampl_px": _safe_std(sac_df["ampl"]) if not sac_df.empty else np.nan,
            f"{prefix}_mean_sacc_avg_vel": _safe_mean(sac_df["avg_vel"]) if not sac_df.empty else np.nan,
            f"{prefix}_mean_sacc_peak_vel": _safe_mean(sac_df["peak_vel"]) if not sac_df.empty else np.nan,
            f"{prefix}_backward_sacc_prop": backward_prop,
            f"{prefix}_ratio_progress_regress": ratio_prog_reg,
            # Category C: Reading & AOI (14; trial + subline + line separated)
            f"{prefix}_dwell_time_trial_ms": dwell_trial_ms,
            f"{prefix}_n_regress_trial": n_regress_trial,
            f"{prefix}_n_within_line_regress_trial": n_within_reg,
            f"{prefix}_n_between_line_regress_trial": n_between_reg,
            f"{prefix}_subline_mean_dwell_ms": _safe_mean(sub_df["dwell_time_aoi"]),
            f"{prefix}_subline_mean_first_fix_dur_ms": _safe_mean(sub_df["first_fix_dur_aoi"]),
            f"{prefix}_subline_mean_first_visit_dwell_ms": _safe_mean(sub_df["dwell_time_first_visit_aoi"]),
            f"{prefix}_subline_mean_rereading_dwell_ms": _safe_mean(sub_df["dwell_time_rereading_aoi"]),
            f"{prefix}_subline_mean_revisits": _safe_mean(sub_df["n_revisits_aoi"]),
            f"{prefix}_subline_skipped_prop": _safe_mean(sub_df["skipped_aoi"]),
            f"{prefix}_line_mean_dwell_ms": _safe_mean(line_df["dwell_time_aoi"]) if not line_df.empty else np.nan,
            f"{prefix}_line_mean_rereading_dwell_ms": _safe_mean(line_df["dwell_time_rereading_aoi"]) if not line_df.empty else np.nan,
            f"{prefix}_line_mean_revisits": _safe_mean(line_df["n_revisits_aoi"]) if not line_df.empty else np.nan,
            f"{prefix}_reading_speed_aoi_per_sec": reading_speed_aoi_per_sec,
        }

        # Category D: QC & Pupil kept strictly separate from primary predictive features
        if not raw_df.empty:
            zero_both = (
                (raw_df["gaze_x_left"] == 0)
                & (raw_df["gaze_y_left"] == 0)
                & (raw_df["gaze_x_right"] == 0)
                & (raw_df["gaze_y_right"] == 0)
            )
            zero_both_pct = float(zero_both.mean() * 100.0)
            valid_pupil = (raw_df["pupil_left"] > 0) & (raw_df["pupil_right"] > 0)
            valid_pupil_pct = float(valid_pupil.mean() * 100.0)
            p_left = raw_df.loc[raw_df["pupil_left"] > 0, "pupil_left"]
            p_right = raw_df.loc[raw_df["pupil_right"] > 0, "pupil_right"]
            p_left_mean = float(p_left.mean()) if not p_left.empty else np.nan
            p_right_mean = float(p_right.mean()) if not p_right.empty else np.nan
        else:
            zero_both_pct = np.nan
            valid_pupil_pct = np.nan
            p_left_mean = np.nan
            p_right_mean = np.nan

        qc_pupil: dict[str, float] = {
            f"{prefix}_qc_zero_gaze_both_pct": zero_both_pct,
            f"{prefix}_qc_valid_pupil_pct": valid_pupil_pct,
            f"{prefix}_pupil_left_valid_mean": p_left_mean,
            f"{prefix}_pupil_right_valid_mean": p_right_mean,
        }
        return primary, qc_pupil

    @staticmethod
    def build_feature_dictionary(tasks_cfg: dict[str, Any]) -> pd.DataFrame:
        """Build structured feature dictionary with category, task, units, and calculation method."""
        templates = [
            ("n_fix_trial", "fixation", "count", "Author-supplied total fixation count in trial"),
            ("sum_fix_dur_ms", "fixation", "ms", "Author-supplied sum of fixation durations in trial"),
            ("mean_fix_dur_ms", "fixation", "ms", "Author-supplied mean fixation duration in trial"),
            ("median_fix_dur_ms", "fixation", "ms", "Median of fixation duration_ms across trial fixations"),
            ("std_fix_dur_ms", "fixation", "ms", "Sample SD (ddof=1) of fixation duration_ms"),
            ("q90_fix_dur_ms", "fixation", "ms", "90th percentile of fixation duration_ms"),
            ("fix_rate_hz", "fixation", "fixations/s", "n_fix_trial divided by raw recording duration ((t_max - t_min)/1e6 s)"),
            ("mean_fix_disp_x", "fixation", "deg/px_unit", "Mean horizontal fixation dispersion (disp_x)"),
            ("mean_fix_disp_y", "fixation", "deg/px_unit", "Mean vertical fixation dispersion (disp_y)"),
            ("n_sacc_trial", "saccade", "count", "Author-supplied total saccade count in trial"),
            ("mean_sacc_dur_ms", "saccade", "ms", "Author-supplied mean saccade duration in trial"),
            ("median_sacc_dur_ms", "saccade", "ms", "Median saccade duration_ms across trial saccades"),
            ("mean_sacc_ampl_px", "saccade", "px", "Author-supplied mean saccade amplitude in trial"),
            ("median_sacc_ampl_px", "saccade", "px", "Median saccade ampl across trial saccades"),
            ("std_sacc_ampl_px", "saccade", "px", "Sample SD (ddof=1) of saccade ampl"),
            ("mean_sacc_avg_vel", "saccade", "px/s", "Mean saccade avg_vel across trial saccades"),
            ("mean_sacc_peak_vel", "saccade", "px/s", "Mean saccade peak_vel across trial saccades"),
            ("backward_sacc_prop", "saccade", "proportion [0,1]", "Fraction of saccades with end_x - start_x < 0"),
            ("ratio_progress_regress", "saccade", "ratio", "Author-supplied progressive-to-regressive ratio"),
            ("dwell_time_trial_ms", "reading_aoi", "ms", "Author-supplied total trial dwell/reading duration"),
            ("n_regress_trial", "reading_aoi", "count", "Author-supplied total regressions in trial"),
            ("n_within_line_regress_trial", "reading_aoi", "count", "Author-supplied within-line regressions"),
            ("n_between_line_regress_trial", "reading_aoi", "count", "Author-supplied between-line regressions"),
            ("subline_mean_dwell_ms", "reading_aoi", "ms", "Mean dwell_time_aoi over aoi_kind == 'subline'"),
            ("subline_mean_first_fix_dur_ms", "reading_aoi", "ms", "Mean first_fix_dur_aoi over visited subline AOIs"),
            ("subline_mean_first_visit_dwell_ms", "reading_aoi", "ms", "Mean dwell_time_first_visit_aoi over subline AOIs"),
            ("subline_mean_rereading_dwell_ms", "reading_aoi", "ms", "Mean dwell_time_rereading_aoi over subline AOIs"),
            ("subline_mean_revisits", "reading_aoi", "count/AOI", "Mean n_revisits_aoi over subline AOIs"),
            ("subline_skipped_prop", "reading_aoi", "proportion [0,1]", "Mean skipped_aoi across subline AOIs"),
            ("line_mean_dwell_ms", "reading_aoi", "ms", "Mean dwell_time_aoi over aoi_kind == 'line'"),
            ("line_mean_rereading_dwell_ms", "reading_aoi", "ms", "Mean dwell_time_rereading_aoi over line AOIs"),
            ("line_mean_revisits", "reading_aoi", "count/line", "Mean n_revisits_aoi over line AOIs"),
            ("reading_speed_aoi_per_sec", "reading_aoi", "AOIs/s", "n_subline_aois divided by (dwell_time_trial_ms / 1000)"),
        ]
        rows = []
        for task_name, tmeta in tasks_cfg.items():
            p = tmeta["prefix"]
            for suffix, cat, unit, desc in templates:
                rows.append({
                    "feature_name": f"{p}_{suffix}",
                    "task": task_name,
                    "category": cat,
                    "unit": unit,
                    "role": "primary_predictive",
                    "description": desc,
                })
            for suffix, unit, desc in (
                ("qc_zero_gaze_both_pct", "%", "Percentage of raw samples with zero-encoded gaze in both eyes"),
                ("qc_valid_pupil_pct", "%", "Percentage of raw samples with pupil_left > 0 and pupil_right > 0"),
                ("pupil_left_valid_mean", "mm_device_units", "Mean left pupil over pupil_left > 0 samples"),
                ("pupil_right_valid_mean", "mm_device_units", "Mean right pupil over pupil_right > 0 samples"),
            ):
                rows.append({
                    "feature_name": f"{p}_{suffix}",
                    "task": task_name,
                    "category": "qc_pupil",
                    "unit": unit,
                    "role": "qc_only_separate",
                    "description": desc,
                })
        for cname, unit, desc in (
            ("contrast_T5_vs_T4_mean_fix_dur_ratio", "ratio", "T5_mean_fix_dur_ms / T4_mean_fix_dur_ms"),
            ("contrast_T5_vs_T4_reading_speed_ratio", "ratio", "T5_reading_speed_aoi_per_sec / T4_reading_speed_aoi_per_sec"),
            ("contrast_T5_vs_T4_backward_sacc_diff", "difference", "T5_backward_sacc_prop - T4_backward_sacc_prop"),
            ("contrast_T1_vs_T4_mean_fix_dur_ratio", "ratio", "T1_mean_fix_dur_ms / T4_mean_fix_dur_ms"),
        ):
            rows.append({
                "feature_name": cname,
                "task": "cross_task_contrast",
                "category": "task_contrast",
                "unit": unit,
                "role": "optional_contrast",
                "description": desc,
            })
        return pd.DataFrame(rows)

    def run(self) -> dict[str, Any]:
        t0 = time.perf_counter()
        tracemalloc.start()

        processed_dir = Path(self.config["processed_dir"])
        manifest_df = pd.read_csv(self.config["manifest_path"])
        manifest_df["subject_id"] = manifest_df["subject_id"].astype(str)
        eligible_df = manifest_df[manifest_df["inclusion_status"] == "included"].copy()
        subject_ids = sorted(eligible_df["subject_id"].unique().tolist())

        # Separate participant-label mapping
        labels_df = (
            eligible_df[["subject_id", "original_label", "mapped_label"]]
            .drop_duplicates(subset=["subject_id"])
            .sort_values("subject_id")
            .reset_index(drop=True)
        )
        if len(labels_df) != len(subject_ids):
            raise ValueError("Duplicate participant rows found in labels mapping.")

        tasks_cfg: dict[str, Any] = self.config["tasks"]

        # Load cleaned per-task Parquet files indexed by string subject_id
        loaded: dict[str, dict[str, dict[str, pd.DataFrame]]] = {}
        for task_name in tasks_cfg:
            task_dir = processed_dir / task_name
            loaded[task_name] = {}
            for ftype in ("raw", "fixations", "saccades", "metrics"):
                df = pd.read_parquet(task_dir / f"{ftype}_cleaned.parquet")
                df["subject_id"] = df["subject_id"].astype(str)
                loaded[task_name][ftype] = {sid: grp for sid, grp in df.groupby("subject_id")}

        task_tables: dict[str, list[dict[str, Any]]] = {t: [] for t in tasks_cfg}
        combined_rows: list[dict[str, Any]] = []
        qc_pupil_rows: list[dict[str, Any]] = []

        for sid in subject_ids:
            comb_rec: dict[str, Any] = {"subject_id": sid}
            qc_rec: dict[str, Any] = {"subject_id": sid}
            for task_name, tmeta in tasks_cfg.items():
                prefix = tmeta["prefix"]
                n_sub = int(tmeta["n_subline_aois"])
                primary, qc_p = self.compute_task_features_for_subject(
                    prefix=prefix,
                    n_subline_aois=n_sub,
                    raw_df=loaded[task_name]["raw"].get(sid, pd.DataFrame()),
                    fix_df=loaded[task_name]["fixations"].get(sid, pd.DataFrame()),
                    sac_df=loaded[task_name]["saccades"].get(sid, pd.DataFrame()),
                    met_df=loaded[task_name]["metrics"].get(sid, pd.DataFrame()),
                )
                task_tables[task_name].append({"subject_id": sid, **primary})
                comb_rec.update(primary)
                qc_rec.update(qc_p)

            if self.config.get("compute_task_contrasts", True):
                comb_rec["contrast_T5_vs_T4_mean_fix_dur_ratio"] = (
                    comb_rec["T5_mean_fix_dur_ms"] / comb_rec["T4_mean_fix_dur_ms"]
                )
                comb_rec["contrast_T5_vs_T4_reading_speed_ratio"] = (
                    comb_rec["T5_reading_speed_aoi_per_sec"] / comb_rec["T4_reading_speed_aoi_per_sec"]
                )
                comb_rec["contrast_T5_vs_T4_backward_sacc_diff"] = (
                    comb_rec["T5_backward_sacc_prop"] - comb_rec["T4_backward_sacc_prop"]
                )
                comb_rec["contrast_T1_vs_T4_mean_fix_dur_ratio"] = (
                    comb_rec["T1_mean_fix_dur_ms"] / comb_rec["T4_mean_fix_dur_ms"]
                )

            combined_rows.append(comb_rec)
            qc_pupil_rows.append(qc_rec)

        combined_df = pd.DataFrame(combined_rows).sort_values("subject_id").reset_index(drop=True)
        qc_pupil_df = pd.DataFrame(qc_pupil_rows).sort_values("subject_id").reset_index(drop=True)

        # Save labels, task-specific tables, combined table (with & without contrasts), and QC/pupil table
        labels_df.to_parquet(self.features_dir / "etdd70_labels.parquet", index=False)
        labels_df.to_csv(self.features_dir / "etdd70_labels.csv", index=False)

        saved_paths: list[str] = [str(self.features_dir / "etdd70_labels.parquet")]
        for task_name, rows in task_tables.items():
            tdf = pd.DataFrame(rows).sort_values("subject_id").reset_index(drop=True)
            tp = self.features_dir / f"etdd70_features_{task_name}.parquet"
            tdf.to_parquet(tp, index=False)
            saved_paths.append(str(tp))

        contrast_cols = [c for c in combined_df.columns if c.startswith("contrast_")]
        combined_3task_df = combined_df.drop(columns=contrast_cols)
        combined_3task_df.to_parquet(self.features_dir / "etdd70_features_combined_3task.parquet", index=False)
        combined_df.to_parquet(self.features_dir / "etdd70_features_combined_with_contrasts.parquet", index=False)
        combined_df.to_csv(self.features_dir / "etdd70_features_combined_with_contrasts.csv", index=False)
        qc_pupil_df.to_parquet(self.features_dir / "etdd70_qc_pupil_separate.parquet", index=False)
        saved_paths.extend([
            str(self.features_dir / "etdd70_features_combined_3task.parquet"),
            str(self.features_dir / "etdd70_features_combined_with_contrasts.parquet"),
            str(self.features_dir / "etdd70_qc_pupil_separate.parquet"),
        ])

        # Feature dictionary
        fdict_df = self.build_feature_dictionary(tasks_cfg)
        fdict_df.to_csv(self.reports_dir / "feature_dictionary.csv", index=False)

        # Leakage & Quality Control Audit across predictive columns
        pred_cols = [c for c in combined_df.columns if c != "subject_id"]
        forbidden_hits = check_forbidden_features(pred_cols, self.config.get("forbidden_columns", []))

        non_numeric = [c for c in pred_cols if not pd.api.types.is_numeric_dtype(combined_df[c])]
        inf_counts = {c: int(np.isinf(combined_df[c]).sum()) for c in pred_cols if np.isinf(combined_df[c]).any()}
        missing_counts = {c: int(combined_df[c].isna().sum()) for c in pred_cols if combined_df[c].isna().any()}
        constant_cols = [c for c in pred_cols if combined_df[c].nunique(dropna=True) <= 1]

        # Highly collinear pairs (|r| >= 0.98) documented without removing inside feature extraction
        corr = combined_3task_df.drop(columns=["subject_id"]).corr().abs()
        upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
        high_corr_pairs = [
            {"feature_a": col, "feature_b": row_idx, "abs_r": round(float(upper.loc[row_idx, col]), 4)}
            for col in upper.columns
            for row_idx in upper.index
            if pd.notna(upper.loc[row_idx, col]) and upper.loc[row_idx, col] >= 0.98
        ]

        missingness_report = pd.DataFrame([
            {
                "feature_name": c,
                "missing_count": int(combined_df[c].isna().sum()),
                "missing_pct": round(float(combined_df[c].isna().mean() * 100.0), 2),
                "is_constant": c in constant_cols,
            }
            for c in pred_cols
        ])
        missingness_report.to_csv(self.reports_dir / "feature_missingness_report.csv", index=False)

        elapsed_sec = round(time.perf_counter() - t0, 3)
        _, peak_mem_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        qc_summary = {
            "dataset_id": "etdd70",
            "n_participants": len(combined_df),
            "unique_subject_ids": int(combined_df["subject_id"].nunique()),
            "class_distribution": labels_df["original_label"].value_counts().to_dict(),
            "n_features_per_task": {t: len(task_tables[t][0]) - 1 for t in tasks_cfg},
            "n_features_combined_3task": len(combined_3task_df.columns) - 1,
            "n_features_contrasts": len(contrast_cols),
            "n_features_combined_total": len(pred_cols),
            "n_features_qc_pupil_separate": len(qc_pupil_df.columns) - 1,
            "feature_to_participant_ratio_per_task": round((len(task_tables[next(iter(tasks_cfg))][0]) - 1) / len(combined_df), 3),
            "feature_to_participant_ratio_combined": round(len(pred_cols) / len(combined_df), 3),
            "forbidden_feature_hits": forbidden_hits,
            "non_numeric_columns": non_numeric,
            "infinite_value_columns": inf_counts,
            "missing_value_columns": missing_counts,
            "constant_columns": constant_cols,
            "high_collinear_pairs_ge_098_count": len(high_corr_pairs),
            "high_collinear_pairs_sample": high_corr_pairs[:10],
            "execution_time_sec": elapsed_sec,
            "peak_traced_memory_mb": round(peak_mem_bytes / (1024**2), 2),
            "saved_feature_files": saved_paths,
        }
        with (self.reports_dir / "feature_qc_and_leakage_audit.json").open("w", encoding="utf-8") as fh:
            json.dump(qc_summary, fh, indent=2)

        provenance = {
            "config": self.config,
            "outputs": saved_paths,
            "qc_summary": qc_summary,
        }
        with (self.reports_dir / "feature_provenance_manifest.json").open("w", encoding="utf-8") as fh:
            json.dump(provenance, fh, indent=2)

        self.logger.info("ETDD70 feature extraction complete: %s", qc_summary)
        return qc_summary
