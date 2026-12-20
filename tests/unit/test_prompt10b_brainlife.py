"""Unit tests for Prompt 10B Brainlife app verification, aroma guard, and execution log gate."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from dyslec.automation import BrainlifeClient
from scripts.antigravity_controller import verify_etdd70_hashes


def test_brainlife_fmriprep_config_rejects_aroma_and_inspects_app(monkeypatch):
    cfg = BrainlifeClient.build_fmriprep_job_config()
    assert cfg["space"] == "MNI152NLin2009cAsym"
    assert cfg["resolution"] == "2mm"
    assert cfg["aroma"] is False

    with pytest.raises(ValueError, match="aroma=True is unsupported"):
        BrainlifeClient.build_fmriprep_job_config(aroma=True)

    class _FakeResp:
        def __init__(self, data):
            self._data = data

        def raise_for_status(self):
            return None

        def json(self):
            return self._data

    monkeypatch.setattr(
        "dyslec.automation.clients.requests.get",
        lambda *a, **kw: _FakeResp({
            "_id": "5c61c69f14027a01b14adcb3",
            "name": "fMRIPrep - Volume Output",
            "removed": False,
            "stats": {
                "requested": 137032,
                "serviceinfo": {"service": "brainlife/app-fmriprep", "success_rate": 72.13},
                "resources": [{"name": "quartz @ IU"}],
            },
            "config": {"t1": {}, "fmri": {}, "space": {}, "resolution": {}},
        }),
    )
    meta = BrainlifeClient().inspect_app("5c61c69f14027a01b14adcb3")
    assert meta["app_id"] == "5c61c69f14027a01b14adcb3"
    assert meta["removed"] is False
    assert "quartz @ IU" in meta["resources"]


def test_prompt10b_logs_and_derivatives_ledger_honest(tmp_path, monkeypatch):
    from dyslec.preprocessing.prompt10b_mri import run_prompt10b_readiness_and_pilot_gate
    import pandas as pd

    # Mock remote API calls cleanly for deterministic CI test
    import dyslec.preprocessing.prompt10b_mri as p10b

    monkeypatch.setattr(
        BrainlifeClient,
        "inspect_app",
        lambda self, aid: {"app_id": aid, "removed": False, "resources": ["quartz @ IU"]},
    )
    monkeypatch.setattr(
        p10b,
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
    res = run_prompt10b_readiness_and_pilot_gate(
        logs_dir=tmp_path / "logs",
        participant_manifest_csv=tmp_path / "part.csv",
        derivatives_manifest_csv=tmp_path / "deriv.csv",
    )
    assert res["pilot_execution_status"] == "BLOCKED"
    log_lines = (tmp_path / "logs" / "prompt10b_execution.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(log_lines) >= 4
    events = [json.loads(line)["event"] for line in log_lines]
    assert "brainlife_apps_verified" in events
    deriv = pd.read_csv(tmp_path / "deriv.csv")
    assert bool(deriv.loc[0, "derivatives_generated"]) is False


def test_prompt10b_etdd70_preserved():
    res = verify_etdd70_hashes(".")
    if res["7A_results"]["exists"]:
        assert all(v["match"] is True for v in res.values())
