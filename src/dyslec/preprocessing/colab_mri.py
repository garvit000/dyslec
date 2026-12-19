"""Google Colab and portable pre-flight checks, BIDS audit, and pilot validation for ds003126."""

from __future__ import annotations

import ctypes
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any, Literal

import nibabel as nib
import pandas as pd

from dyslec.datasets.downloader import compute_file_checksum
from dyslec.preprocessing.fmriprep_runner import strip_sub_prefix

HISTORICAL_MISSING_EVENT_RUNS: tuple[tuple[str, str], ...] = (
    ("sub-047EPKL011041", "run-01"),
    ("sub-047EPKL011049", "run-02"),
    ("sub-047EPKL012017", "run-02"),
    ("sub-047EPKL012071", "run-01"),
    ("sub-047EPKL012071", "run-02"),
    ("sub-047EPKL012071", "run-03"),
)


def build_colab_workspace_paths(
    drive_root: str | Path = "/content/drive/MyDrive/Dyslec_MRI",
    local_work_root: str | Path = "/content/ds003126_work",
    repo_root: str | Path = ".",
) -> dict[str, Path]:
    """Return structured local scratch vs. Google Drive persistent paths for ds003126."""
    drive = Path(drive_root)
    work = Path(local_work_root)
    ds_root = drive / "ds003126"
    return {
        "repo_root": Path(repo_root),
        "drive_root": drive,
        "raw_bids_dir": ds_root / "raw",
        "derivatives_dir": ds_root / "derivatives" / "fmriprep",
        "logs_dir": ds_root / "logs",
        "manifests_dir": ds_root / "manifests",
        "qc_dir": ds_root / "qc",
        "work_dir": work / "fmriprep_pilot",
        "templateflow_dir": work / "templateflow",
        "fs_license_path": drive / "secrets" / "freesurfer_license.txt",
        "pilot_manifest_path": ds_root / "manifests" / "pilot_run_manifest.json",
    }


def _detect_total_ram_gb() -> float | None:
    """Detect physical system RAM in GiB across Linux and Windows without extra deps."""
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("MemTotal:"):
                kb = int(line.split()[1])
                return round(kb / (1024**2), 2)
    if sys.platform.startswith("win"):
        class _MemoryStatusEx(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        status = _MemoryStatusEx()
        status.dwLength = ctypes.sizeof(_MemoryStatusEx)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):  # type: ignore[attr-defined]
            return round(status.ullTotalPhys / (1024**3), 2)
    return None


def _disk_stats_gb(path: str | Path) -> tuple[float, float] | None:
    """Return (free_gb, total_gb) for the nearest existing ancestor of path."""
    target = Path(path).resolve()
    while not target.exists() and target != target.parent:
        target = target.parent
    if not target.exists():
        return None
    usage = shutil.disk_usage(target)
    return round(usage.free / (1024**3), 2), round(usage.total / (1024**3), 2)


def _installed_package_versions(packages: tuple[str, ...]) -> dict[str, str]:
    versions: dict[str, str] = {}
    for pkg in packages:
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = "NOT_INSTALLED"
    return versions


def audit_colab_runtime(
    local_path: str | Path = ".",
    drive_path: str | Path | None = None,
    check_network: bool = False,
) -> dict[str, Any]:
    """Capture runtime OS, CPU, RAM, local/Drive disk, GPU note, and neuroimaging packages."""
    local_stats = _disk_stats_gb(local_path)
    drive_mounted = bool(drive_path is not None and Path(drive_path).exists())
    drive_stats = _disk_stats_gb(drive_path) if drive_mounted and drive_path is not None else None

    gpu_available = False
    gpu_model: str | None = None
    nvsmi = shutil.which("nvidia-smi")
    if nvsmi:
        proc = subprocess.run(
            [nvsmi, "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            gpu_available = True
            gpu_model = proc.stdout.strip().splitlines()[0]

    network_ok: bool | None = None
    if check_network:
        try:
            req = urllib.request.Request("https://openneuro.org", method="HEAD")
            with urllib.request.urlopen(req, timeout=10):
                network_ok = True
        except Exception:
            network_ok = False

    in_colab = "google.colab" in sys.modules or "COLAB_RELEASE_TAG" in os.environ
    pkgs = _installed_package_versions(
        ("nibabel", "pandas", "numpy", "scipy", "pyyaml", "pydantic", "nilearn", "pybids", "dipy", "nipype")
    )
    return {
        "in_google_colab": in_colab,
        "runtime_type": "google_colab" if in_colab else platform.system().lower(),
        "os_platform": platform.platform(),
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "ram_total_gb": _detect_total_ram_gb(),
        "local_path": str(local_path),
        "local_free_disk_gb": local_stats[0] if local_stats else None,
        "local_total_disk_gb": local_stats[1] if local_stats else None,
        "drive_mounted": drive_mounted,
        "drive_free_disk_gb": drive_stats[0] if drive_stats else None,
        "drive_total_disk_gb": drive_stats[1] if drive_stats else None,
        "gpu_available": gpu_available,
        "gpu_model": gpu_model,
        "gpu_note": "fMRIPrep MRI preprocessing is CPU/RAM/disk bound; GPU runtime is not required.",
        "network_reachable_openneuro": network_ok,
        "packages": pkgs,
    }


def assess_mri_storage_budget(
    local_free_gb: float,
    drive_free_gb: float | None,
    dataset_already_on_drive: bool,
    fs_no_reconall: bool = False,
    require_container_pull: bool = True,
) -> dict[str, Any]:
    """Compare conservative MRI preprocessing storage needs against local and Drive free space."""
    raw_req = 0.0 if dataset_already_on_drive else 4.0
    container_req = 15.0 if require_container_pull else 0.0
    templateflow_req = 2.5
    pilot_scratch_req = 25.0
    deriv_req = 10.0 if fs_no_reconall else 20.0
    logs_req = 1.0

    local_req_total = container_req + templateflow_req + pilot_scratch_req
    drive_req_total = raw_req + deriv_req + logs_req

    local_ok = local_free_gb >= local_req_total
    drive_ok = drive_free_gb is not None and drive_free_gb >= drive_req_total

    reasons: list[str] = []
    if not local_ok:
        reasons.append(
            f"Local scratch disk ({local_free_gb:.2f} GB free) is below estimated local peak ({local_req_total:.2f} GB)."
        )
    if drive_free_gb is None:
        reasons.append("Google Drive / persistent target volume is not mounted or measurable.")
    elif not drive_ok:
        reasons.append(
            f"Persistent Drive storage ({drive_free_gb:.2f} GB free) is below estimated requirement ({drive_req_total:.2f} GB)."
        )

    return {
        "local_free_gb": round(local_free_gb, 2),
        "local_required_gb": round(local_req_total, 2),
        "local_breakdown_gb": {
            "fmriprep_container_upper": container_req,
            "templateflow_cache_upper": templateflow_req,
            "pilot_work_dir_upper": pilot_scratch_req,
        },
        "local_sufficient": local_ok,
        "drive_free_gb": None if drive_free_gb is None else round(drive_free_gb, 2),
        "drive_required_gb": round(drive_req_total, 2),
        "drive_breakdown_gb": {
            "raw_ds003126_if_needed": raw_req,
            "permanent_derivatives_upper": deriv_req,
            "logs_and_manifests": logs_req,
        },
        "drive_sufficient": drive_ok,
        "overall_sufficient": bool(local_ok and drive_ok),
        "blocking_reasons": reasons,
    }


def discover_ds003126_dataset(candidate_dirs: list[str | Path]) -> dict[str, Any]:
    """Search candidate BIDS root paths without triggering any network download."""
    checked: list[str] = []
    for cand in candidate_dirs:
        root = Path(cand)
        checked.append(str(root))
        desc_path = root / "dataset_description.json"
        part_path = root / "participants.tsv"
        if root.exists() and (desc_path.exists() or part_path.exists()):
            version: str | None = None
            name: str | None = None
            if desc_path.exists():
                desc = json.loads(desc_path.read_text(encoding="utf-8"))
                name = desc.get("Name")
                version = desc.get("DatasetVersion") or desc.get("BIDSVersion")
            subj_dirs = [p for p in root.iterdir() if p.is_dir() and p.name.startswith("sub-")]
            return {
                "found": True,
                "raw_bids_dir": str(root),
                "dataset_name": name,
                "description_version_field": version,
                "has_dataset_description": desc_path.exists(),
                "has_participants_tsv": part_path.exists(),
                "has_bold_json": (root / "task-read_bold.json").exists(),
                "has_fmap_dir": any((s / "fmap").exists() for s in subj_dirs),
                "subject_dir_count": len(subj_dirs),
                "checked_paths": checked,
            }
    return {
        "found": False,
        "raw_bids_dir": None,
        "checked_paths": checked,
    }


def verify_ds003126_checksums(raw_bids_dir: str | Path, checksum_csv: str | Path) -> dict[str, Any]:
    """Verify SHA-256 digests of raw ds003126 files against a manifest CSV."""
    root = Path(raw_bids_dir)
    manifest = Path(checksum_csv)
    if not manifest.exists():
        raise FileNotFoundError(f"Checksum manifest not found: {manifest}")
    df = pd.read_csv(manifest)
    missing_files: list[str] = []
    mismatched_files: list[str] = []
    verified_count = 0

    for _, row in df.iterrows():
        rel = str(row["file_name"])
        expected = str(row["local_sha256"]).strip().lower()
        target = root / rel
        if not target.exists():
            missing_files.append(rel)
            continue
        actual = compute_file_checksum(target, algorithm="sha256")
        if actual == expected:
            verified_count += 1
        else:
            mismatched_files.append(rel)

    total = len(df)
    passed = total > 0 and not missing_files and not mismatched_files
    return {
        "passed": passed,
        "total_manifest_files": total,
        "verified_count": verified_count,
        "missing_files": missing_files,
        "mismatched_files": mismatched_files,
    }


def audit_ds003126_missing_events_and_metadata(
    raw_bids_dir: str | Path,
    target_runs: tuple[tuple[str, str], ...] = HISTORICAL_MISSING_EVENT_RUNS,
) -> dict[str, Any]:
    """Re-verify group counts, BIDS acquisition metadata, and missing-events BOLD runs from raw BIDS."""
    root = Path(raw_bids_dir)
    part_df = pd.read_csv(root / "participants.tsv", sep="\t")
    group_map = {str(r["participant_id"]): str(r["group"]) for _, r in part_df.iterrows()}

    root_bold_meta: dict[str, Any] = {}
    root_bold_json = root / "task-read_bold.json"
    if root_bold_json.exists():
        root_bold_meta = json.loads(root_bold_json.read_text(encoding="utf-8"))

    run_records: list[dict[str, Any]] = []
    all_missing_events: list[dict[str, Any]] = []

    for sid, grp in group_map.items():
        sub_dir = root / sid
        bold_files = sorted(sub_dir.rglob("*_bold.nii.gz")) if sub_dir.exists() else []
        event_stems = (
            {p.name.replace("_events.tsv", "") for p in sub_dir.rglob("*_events.tsv")}
            if sub_dir.exists()
            else set()
        )
        valid_count = 0
        per_sub_rows: list[dict[str, Any]] = []
        for bf in bold_files:
            stem = bf.name.replace("_bold.nii.gz", "")
            run_id = next((tok for tok in stem.split("_") if tok.startswith("run-")), "run-unknown")
            sidecar = bf.with_name(f"{stem}_bold.json")
            meta = dict(root_bold_meta)
            if sidecar.exists():
                meta.update(json.loads(sidecar.read_text(encoding="utf-8")))
            has_events = stem in event_stems
            if has_events:
                valid_count += 1
            img = nib.load(str(bf))
            shape = tuple(int(x) for x in img.shape)
            n_vols = shape[3] if len(shape) == 4 else 1
            entry = {
                "subject_id": sid,
                "group": grp,
                "run_id": run_id,
                "bold_exists": True,
                "json_sidecar_exists": sidecar.exists() or root_bold_json.exists(),
                "events_tsv_exists": has_events,
                "n_volumes": n_vols,
                "repetition_time": meta.get("RepetitionTime"),
                "slice_timing_present": "SliceTiming" in meta and bool(meta["SliceTiming"]),
                "phase_encoding_direction": meta.get("PhaseEncodingDirection"),
                "echo_time": meta.get("EchoTime"),
                "task_name": meta.get("TaskName"),
            }
            per_sub_rows.append(entry)
            if not has_events:
                all_missing_events.append(entry)

        for entry in per_sub_rows:
            entry["remaining_valid_runs_for_subject"] = valid_count
            entry["incomplete_or_aborted_run"] = entry["n_volumes"] < 50
            run_records.append(entry)

    indexed = {(r["subject_id"], r["run_id"]): r for r in run_records}
    target_audit: list[dict[str, Any]] = []
    for sid, run_id in target_runs:
        if (sid, run_id) in indexed:
            target_audit.append(indexed[(sid, run_id)])
        else:
            target_audit.append({
                "subject_id": sid,
                "group": group_map.get(sid, "MISSING"),
                "run_id": run_id,
                "bold_exists": False,
                "json_sidecar_exists": False,
                "events_tsv_exists": False,
                "n_volumes": 0,
                "remaining_valid_runs_for_subject": sum(
                    1 for r in run_records if r["subject_id"] == sid and r["events_tsv_exists"]
                ),
            })

    group_counts = {str(k): int(v) for k, v in part_df["group"].value_counts().to_dict().items()}
    return {
        "n_participants": len(part_df),
        "group_counts": group_counts,
        "has_fmap_dir": any((root / sid / "fmap").exists() for sid in group_map if (root / sid).exists()),
        "root_bold_metadata": {
            "RepetitionTime": root_bold_meta.get("RepetitionTime"),
            "SliceTiming_present": "SliceTiming" in root_bold_meta and bool(root_bold_meta["SliceTiming"]),
            "PhaseEncodingDirection": root_bold_meta.get("PhaseEncodingDirection"),
            "EchoTime": root_bold_meta.get("EchoTime"),
            "TaskName": root_bold_meta.get("TaskName"),
        },
        "total_missing_events_runs": len(all_missing_events),
        "all_missing_events_runs": all_missing_events,
        "historical_six_runs_audit": target_audit,
    }


def check_container_runtime_feasibility(
    fmriprep_version: str = "24.1.1",
    scratch_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Probe Docker daemon, Apptainer, and Singularity availability without privileged bypasses."""
    probes: dict[str, Any] = {}

    docker_bin = shutil.which("docker")
    docker_ok = False
    docker_version: str | None = None
    if docker_bin:
        ver_proc = subprocess.run([docker_bin, "--version"], capture_output=True, text=True, timeout=10)
        docker_version = ver_proc.stdout.strip() or ver_proc.stderr.strip()
        info_proc = subprocess.run([docker_bin, "info"], capture_output=True, text=True, timeout=15)
        docker_ok = info_proc.returncode == 0
        probes["docker"] = {
            "binary": docker_bin,
            "version": docker_version,
            "daemon_accessible": docker_ok,
            "stderr_tail": info_proc.stderr.strip()[-400:],
        }
    else:
        probes["docker"] = {"binary": None, "daemon_accessible": False}

    apptainer_ok = False
    for tool in ("apptainer", "singularity"):
        exe = shutil.which(tool)
        if exe:
            ver_proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10)
            ok = ver_proc.returncode == 0
            apptainer_ok = apptainer_ok or ok
            probes[tool] = {
                "binary": exe,
                "version": ver_proc.stdout.strip() or ver_proc.stderr.strip(),
                "usable": ok,
            }
        else:
            probes[tool] = {"binary": None, "usable": False}

    recommended: str | None = "docker" if docker_ok else ("apptainer" if apptainer_ok else None)
    blocked = recommended is None
    reason = (
        "No working Docker daemon or Apptainer/Singularity runtime detected in the active environment. "
        "Standard Google Colab cannot run Docker containers; execute on an Ubuntu Cloud VM (Docker) or Linux HPC (Apptainer)."
        if blocked
        else f"Container runtime ready via '{recommended}' for nipreps/fmriprep:{fmriprep_version}."
    )
    return {
        "status": "BLOCKED" if blocked else "READY",
        "pilot_allowed": not blocked,
        "recommended_runtime": recommended,
        "target_image": f"nipreps/fmriprep:{fmriprep_version}",
        "bind_probe_dir": None if scratch_dir is None else str(scratch_dir),
        "failure_or_status_reason": reason,
        "probes": probes,
    }


def run_bids_validator_subprocess(raw_bids_dir: str | Path) -> dict[str, Any]:
    """Run pinned bids-validator if installed locally without modifying raw BIDS data."""
    exe = shutil.which("bids-validator")
    if not exe:
        return {
            "status": "NOT_AVAILABLE",
            "command": f"bids-validator {raw_bids_dir}",
            "message": "bids-validator CLI not installed; install pinned validator or run bids/validator container on supported Linux host.",
        }
    proc = subprocess.run([exe, "--json", str(raw_bids_dir)], capture_output=True, text=True, timeout=120)
    return {
        "status": "PASS" if proc.returncode == 0 else "ERRORS_OR_WARNINGS",
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr[-1000:],
    }


def validate_freesurfer_license(license_path: str | Path) -> dict[str, Any]:
    """Verify FreeSurfer license file exists and looks well-formed without exposing contents."""
    path = Path(license_path)
    if not path.exists():
        return {
            "available": False,
            "path": str(path),
            "note": "FreeSurfer license missing; Family S1 cortical morphometry requires a registered academic license.txt.",
        }
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip()]
    valid = len(lines) >= 3 and "@" in lines[0]
    return {
        "available": valid,
        "path": str(path),
        "line_count_checked": len(lines),
        "note": "License file validated (contents redacted)." if valid else "License file present but malformed (<3 lines or missing email line).",
    }


def select_pilot_participant(
    eligibility_csv: str | Path,
    preferred_subject: str = "sub-047EPKL011005",
    modality: Literal["smri", "task_fmri"] = "task_fmri",
) -> dict[str, Any]:
    """Verify preferred pilot subject eligibility or choose a deterministic technical fallback."""
    df = pd.read_csv(eligibility_csv)
    col = "eligible_primary_task_fmri" if modality == "task_fmri" else "eligible_primary_smri"
    eligible = df[df[col].fillna(False).astype(bool)].copy()
    if eligible.empty:
        raise ValueError(f"No eligible primary participants found for modality '{modality}'.")

    pref_rows = eligible[eligible["subject_id"].astype(str) == preferred_subject]
    if not pref_rows.empty:
        row = pref_rows.iloc[0]
        return {
            "selected_subject": str(row["subject_id"]),
            "original_label": str(row["original_label"]),
            "valid_event_backed_bold_runs": int(row["valid_event_backed_bold_runs"]),
            "selection_basis": "prespecified_preferred_pilot",
        }

    # Deterministic technical fallback: max valid BOLD runs, then sorted subject_id
    fallback = eligible.sort_values(
        by=["valid_event_backed_bold_runs", "subject_id"],
        ascending=[False, True],
    ).iloc[0]
    return {
        "selected_subject": str(fallback["subject_id"]),
        "original_label": str(fallback["original_label"]),
        "valid_event_backed_bold_runs": int(fallback["valid_event_backed_bold_runs"]),
        "selection_basis": f"deterministic_fallback_preferred_unavailable:{preferred_subject}",
    }


def validate_fmriprep_pilot_outputs(derivatives_dir: str | Path, subject_id: str) -> dict[str, Any]:
    """Verify generated fMRIPrep anatomical, functional, confound, and QC HTML deliverables."""
    root = Path(derivatives_dir)
    label = strip_sub_prefix(subject_id)
    html_report = root / f"sub-{label}.html"
    subj_dir = root / f"sub-{label}"

    t1_preproc = sorted(subj_dir.rglob("*_desc-preproc_T1w.nii.gz")) if subj_dir.exists() else []
    bold_preproc = sorted(subj_dir.rglob("*_desc-preproc_bold.nii.gz")) if subj_dir.exists() else []
    masks = sorted(subj_dir.rglob("*_desc-brain_mask.nii.gz")) if subj_dir.exists() else []
    confounds = sorted(subj_dir.rglob("*_desc-confounds_timeseries.tsv")) if subj_dir.exists() else []

    readability_errors: list[str] = []
    checksums: dict[str, str] = {}
    for img_path in [*t1_preproc, *bold_preproc]:
        if img_path.stat().st_size == 0:
            readability_errors.append(f"Empty NIfTI file: {img_path.name}")
            continue
        try:
            _ = nib.load(str(img_path)).shape
            checksums[str(img_path.relative_to(root))] = compute_file_checksum(img_path, "sha256")
        except Exception as exc:
            readability_errors.append(f"Unreadable NIfTI {img_path.name}: {exc}")

    confound_columns_summary: dict[str, dict[str, bool]] = {}
    expected_prefixes = ("trans_x", "rot_x", "framewise_displacement", "dvars")
    for cpath in confounds:
        cols = set(pd.read_csv(cpath, sep="\t", nrows=1).columns)
        confound_columns_summary[cpath.name] = {
            "has_basic_motion_fd_dvars": all(k in cols for k in expected_prefixes),
            "has_acompcor": any(c.startswith("a_comp_cor_") for c in cols),
            "has_cosine": any(c.startswith("cosine_") for c in cols),
        }

    ok = (
        html_report.exists()
        and html_report.stat().st_size > 0
        and len(t1_preproc) >= 1
        and len(bold_preproc) >= 1
        and len(masks) >= 1
        and len(confounds) >= 1
        and not readability_errors
    )
    return {
        "status": "PASS" if ok else "FAILED_OR_PARTIAL",
        "subject_id": f"sub-{label}",
        "html_report_exists": html_report.exists(),
        "n_t1w_preproc": len(t1_preproc),
        "n_bold_preproc": len(bold_preproc),
        "n_brain_masks": len(masks),
        "n_confounds_tsvs": len(confounds),
        "confounds_summary": confound_columns_summary,
        "readability_errors": readability_errors,
        "output_sha256": checksums,
    }


def record_pilot_manifest(manifest_path: str | Path, payload: dict[str, Any]) -> Path:
    """Persist a deterministic JSON manifest for a pilot verification or execution run."""
    dest = Path(manifest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return dest
