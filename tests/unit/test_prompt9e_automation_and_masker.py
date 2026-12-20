"""Unit and mocked integration tests for Antigravity automation controller and BOLD-ROI masking bridge."""

from __future__ import annotations

import json
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
import pytest

from dyslec.automation import AntigravityExecutionController, KaggleAPIClient, NSGRestClient
from dyslec.features import (
    SYNTHETIC_PROVENANCE_TAG,
    TaskFMRIFeatureExtractor,
    extract_masked_roi_timeseries,
    extract_volumetric_gm_roi_summaries,
    validate_mri_feature_table,
)
from dyslec.preprocessing import MRIQualityController
from scripts.antigravity_controller import verify_etdd70_hashes


def _save_nii(path: Path, arr: np.ndarray, tr: float = 2.34) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = nib.Nifti1Image(arr.astype(np.float32), np.diag([2.0, 2.0, 2.0, 1.0]))
    if arr.ndim == 4:
        img.header.set_zooms((2.0, 2.0, 2.0, tr))
    else:
        img.header.set_zooms((2.0, 2.0, 2.0))
    nib.save(img, str(path))
    return path


def test_bold_mask_atlas_bridge_and_s2_gm_fallback(tmp_path):
    rng = np.random.default_rng(12345)
    n_scans = 16
    shape3 = (4, 4, 4)

    bold = np.zeros((*shape3, n_scans), dtype=np.float32)
    # ROI 1 inside mask gets clean signal ~10.0; ROI 2 inside mask gets ~20.0; out-of-mask gets 999.0 noise
    bold[0:2, 0:2, 0:2, :] = 10.0
    bold[2:4, 0:2, 0:2, :] = 20.0
    bold[0:2, 2:4, 2:4, :] = 999.0  # outside brain mask

    mask = np.ones(shape3, dtype=np.float32)
    mask[0:2, 2:4, 2:4] = 0.0  # excluded non-brain region

    atlas = np.zeros(shape3, dtype=np.int32)
    atlas[0:2, 0:2, 0:2] = 1
    atlas[2:4, 0:2, 0:2] = 2
    atlas[0:2, 2:4, 2:4] = 3  # completely outside brain mask

    bold_p = _save_nii(tmp_path / "bold.nii.gz", bold)
    mask_p = _save_nii(tmp_path / "mask.nii.gz", mask)
    atlas_p = _save_nii(tmp_path / "atlas.nii.gz", atlas)

    qc = MRIQualityController()
    ts, meta = extract_masked_roi_timeseries(
        bold_p,
        mask_p,
        atlas_p,
        roi_ids=[1, 2],
        subject_id="sub-SYN001",
        run_id="run-01",
        qc=qc,
        min_voxels_per_roi=2,
        use_nilearn_if_available=False,
    )
    assert ts.shape == (n_scans, 2)
    assert np.allclose(ts[:, 0], 10.0)
    assert np.allclose(ts[:, 1], 20.0)
    assert meta["voxel_counts"] == {"1": 8, "2": 8}

    # ROI 3 has 0 voxels inside brain mask -> raises & emits EMPTY_OR_SMALL_ROI_MASK
    with pytest.raises(ValueError, match="voxels inside brain mask"):
        extract_masked_roi_timeseries(
            bold_p, mask_p, atlas_p, roi_ids=[3], subject_id="sub-SYN001", run_id="run-01", qc=qc
        )
    assert qc.build_summary()["counts_by_code"]["EMPTY_OR_SMALL_ROI_MASK"] == 1

    # End-to-end integration inside TaskFMRIFeatureExtractor without precomputed roi_timeseries
    ev_p = tmp_path / "events.tsv"
    pd.DataFrame({
        "onset": [2.0, 12.0, 22.0],
        "duration": [4.0, 4.0, 4.0],
        "trial_type": ["word", "baseline", "word"],
    }).to_csv(ev_p, sep="\t", index=False)

    conf_p = tmp_path / "confounds.tsv"
    fd = np.full(n_scans, 0.1)
    fd[0] = np.nan
    pd.DataFrame({
        "trans_x": rng.normal(0, 0.02, n_scans),
        "trans_y": rng.normal(0, 0.02, n_scans),
        "trans_z": rng.normal(0, 0.02, n_scans),
        "rot_x": rng.normal(0, 0.002, n_scans),
        "rot_y": rng.normal(0, 0.002, n_scans),
        "rot_z": rng.normal(0, 0.002, n_scans),
        "framewise_displacement": fd,
        "a_comp_cor_00": rng.normal(0, 1, n_scans),
        "cosine_00": np.cos(np.linspace(0, np.pi, n_scans)),
    }).to_csv(conf_p, sep="\t", index=False)

    ext = TaskFMRIFeatureExtractor(
        roi_names=["left_vwfa", "left_ifg"],
        contrasts={"word_gt_base": {"word": 1.0, "baseline": -1.0}},
        provenance_label=SYNTHETIC_PROVENANCE_TAG,
    )
    out = ext.extract_cohort(
        {
            "sub-SYN001": [{
                "run_id": "run-01",
                "bold_path": bold_p,
                "brain_mask_path": mask_p,
                "atlas_path": atlas_p,
                "roi_ids": [1, 2],
                "events_path": ev_p,
                "confounds_path": conf_p,
            }]
        },
        allow_synthetic=True,
    )
    assert int(out.feature_table.loc[0, "n_valid_runs"]) == 1

    # Volumetric S2 GM probability extraction matches smri schema rules
    gm = np.full(shape3, 0.65, dtype=np.float32)
    gm_p = _save_nii(tmp_path / "gm_probseg.nii.gz", gm)
    gm_feats = extract_volumetric_gm_roi_summaries(gm_p, mask_p, atlas_p, {1: "vwfa", 2: "ifg"}, "sub-SYN001")
    smri_s2_df = pd.DataFrame([{
        "subject_id": "sub-SYN001",
        "data_provenance": SYNTHETIC_PROVENANCE_TAG,
        "eligible_smri": True,
        "missing_feature_count": 0,
        "qc_status": "pass",
        **gm_feats,
    }])
    assert validate_mri_feature_table(smri_s2_df, "smri", allow_synthetic=True).is_valid is True


def test_nsg_xml_parsing_kaggle_metadata_and_controller_lifecycle(monkeypatch, tmp_path):
    # 1. Verify NSG XML parsers cleanly extract URIs & flags
    status_xml = """
    <jobstatus>
      <jobHandle>NGBW-JOB-FREESURF_EXPANSE-1234</jobHandle>
      <jobStage>COMPLETED</jobStage>
      <terminalStage>true</terminalStage>
      <failed>false</failed>
      <minPollIntervalSeconds>15</minPollIntervalSeconds>
      <selfUri><url>https://nsgr.sdsc.edu:8443/cipresrest/v1/job/user/NGBW-JOB-FREESURF_EXPANSE-1234</url></selfUri>
      <resultsUri><url>https://nsgr.sdsc.edu:8443/cipresrest/v1/job/user/NGBW-JOB-FREESURF_EXPANSE-1234/output</url></resultsUri>
    </jobstatus>
    """
    st = NSGRestClient.parse_job_status_xml(status_xml)
    assert st["terminal_stage"] is True
    assert st["failed"] is False
    assert st["min_poll_interval_sec"] == 15
    assert st["results_uri"].endswith("/output")

    res_xml = """
    <results>
      <jobfile>
        <filename>freesurfer_stats.tar.gz</filename>
        <downloadUri><url>https://nsgr.sdsc.edu:8443/cipresrest/v1/job/user/job1/output/freesurfer_stats.tar.gz</url></downloadUri>
      </jobfile>
    </results>
    """
    files = NSGRestClient.parse_results_manifest_xml(res_xml)
    assert len(files) == 1 and files[0]["filename"] == "freesurfer_stats.tar.gz"

    # 2. Verify Kaggle kernel-metadata generation & controller gate when confirm_remote=False
    kdir = tmp_path / "kjob"
    meta_path = KaggleAPIClient.build_kernel_metadata(
        kdir, kernel_id="user/ds003126-diag", title="Diag", code_file="diag.ipynb"
    )
    assert json.loads(meta_path.read_text(encoding="utf-8"))["enable_internet"] is True

    ctrl = AntigravityExecutionController(
        repo_root=".",
        state_path=tmp_path / "jobs.json",
        log_path=tmp_path / "ctrl.jsonl",
    )
    blocked = ctrl.submit_kaggle_kernel_job("diag_job", kdir, confirm_remote=False)
    assert blocked.status == "BLOCKED"
    assert ctrl.github.push_main(confirm_push=False)["status"] == "EXTERNAL_APPROVAL_REQUIRED"

    # 3. Mocked Kaggle push -> poll -> download -> SHA-256 verification & resume
    monkeypatch.setattr(ctrl.kaggle, "push_kernel", lambda d: {"kernel_id": "user/ds003126-diag"})
    poll_seq = iter([{"status": "running"}, {"status": "complete"}])
    monkeypatch.setattr(ctrl.kaggle, "get_kernel_status", lambda kid: next(poll_seq))

    def _fake_dl(kid, out_dir):
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        p = out / "kaggle_runtime_diagnostics.json"
        p.write_text('{"ok": true}', encoding="utf-8")
        return [p]

    monkeypatch.setattr(ctrl.kaggle, "download_kernel_outputs", _fake_dl)

    submitted = ctrl.submit_kaggle_kernel_job("diag_job", kdir, confirm_remote=True)
    assert submitted.status == "SUBMITTED"
    assert "diag_job" in ctrl.list_resumable_jobs()

    done_rec = ctrl.monitor_and_retrieve("diag_job", tmp_path / "dl", max_polls=3, sleep_fn=lambda _s: None)
    assert done_rec.status == "COMPLETED"
    assert ctrl.verify_saved_checksums("diag_job") is True

    # Tamper downloaded file -> checksum guard catches it
    (tmp_path / "dl" / "kaggle_runtime_diagnostics.json").write_text("tampered", encoding="utf-8")
    assert ctrl.verify_saved_checksums("diag_job") is False


def test_etdd70_protected_hashes_verified():
    res = verify_etdd70_hashes(".")
    if not res["7A_results"]["exists"]:
        pytest.skip("ETDD70 outputs not present.")
    assert all(v["match"] is True for v in res.values())
