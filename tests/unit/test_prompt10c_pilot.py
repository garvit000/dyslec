"""Unit tests for Prompt 10C Brainlife eligibility checks, explicit approval gates, and QC thresholds."""

from __future__ import annotations

import json

import pandas as pd
import pytest

from dyslec.automation import BrainlifeClient
from dyslec.preprocessing.mri_qc import MRIQCThresholds
from scripts.antigravity_controller import verify_etdd70_hashes


def test_brainlife_account_eligibility_requires_jwt_and_parses_authenticated_profile(monkeypatch):
    monkeypatch.delenv("BRAINLIFE_JWT", raising=False)
    monkeypatch.setattr("dyslec.automation.clients.BrainlifeClient._load_jwt", staticmethod(lambda *a, **k: None))
    unauth = BrainlifeClient().inspect_account_eligibility()
    assert unauth["eligible"] is False
    assert unauth["status"] == "AUTHENTICATION_REQUIRED"

    monkeypatch.setattr("dyslec.automation.clients.BrainlifeClient._load_jwt", staticmethod(lambda *a, **k: "fake.jwt.value"))

    class _Resp:
        def __init__(self, code: int, payload: dict):
            self.status_code = code
            self._payload = payload

        def json(self):
            return self._payload

    def _fake_get(url, headers=None, timeout=30):
        if url.endswith("/auth/user"):
            return _Resp(200, {"username": "researcher"})
        if url.endswith("/warehouse/project"):
            return _Resp(200, {"projects": [{"_id": "proj1"}]})
        return _Resp(200, {"resources": [{"name": "quartz @ IU"}]})

    monkeypatch.setattr("dyslec.automation.clients.requests.get", _fake_get)
    elig = BrainlifeClient().inspect_account_eligibility()
    assert elig["eligible"] is True
    assert elig["status"] == "VERIFIED"
    assert elig["projects_count"] == 1
    assert "quartz @ IU" in elig["resources_accessible"]


def test_prompt10c_pilot_gate_blocks_without_explicit_confirmations_and_preserves_qc_thresholds(tmp_path, monkeypatch):
    import dyslec.preprocessing.prompt10c_mri as p10c

    monkeypatch.setattr(
        BrainlifeClient,
        "inspect_app",
        lambda self, aid: {"app_id": aid, "removed": False, "resources": ["quartz @ IU"]},
    )
    monkeypatch.setattr(
        p10c,
        "verify_live_ds003126_metadata_and_tree",
        lambda pilot_subject="sub-047EPKL011005": {
            "dataset_id": "ds003126",
            "verified_tag": "1.4.0",
            "pilot_subject": pilot_subject,
            "pilot_subset_file_count": 11,
            "pilot_subset_mb": 68.36,
            "pilot_trial_types_verified": ["fixation", "pseudohomophone", "word"],
            "participant_manifest_df": pd.DataFrame([{"subject_id": pilot_subject}]),
        },
    )

    res = p10c.run_prompt10c_pilot_authorization_and_qc(
        confirm_external_upload=False,
        confirm_job_submit=False,
        logs_dir=tmp_path / "logs",
        participant_manifest_csv=tmp_path / "part.csv",
        derivatives_manifest_csv=tmp_path / "deriv.csv",
    )
    assert res["execution_status"] == "BLOCKED"
    assert res["participants_processed"] == 0
    assert res["derivatives_generated"] == 0
    assert res["cohort_scaleup_authorized"] is False
    assert MRIQCThresholds().max_mean_fd_mm == 0.5
    assert MRIQCThresholds().max_fd_outlier_pct == 25.0
    assert res["qc_thresholds"]["max_mean_fd_mm"] == 0.5
    assert res["qc_thresholds"]["max_fd_outlier_pct"] == 25.0

    log_events = [
        json.loads(line)["event"]
        for line in (tmp_path / "logs" / "prompt10c_execution.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert "brainlife_cli_and_auth" in log_events
    assert "pilot_execution_gate" in log_events
    deriv = pd.read_csv(tmp_path / "deriv.csv")
    assert bool(deriv.loc[0, "derivatives_generated"]) is False


def test_prompt10c_etdd70_checksums_preserved():
    res = verify_etdd70_hashes(".")
    if res["7A_results"]["exists"]:
        assert all(v["match"] is True for v in res.values())
