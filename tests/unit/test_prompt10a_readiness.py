"""Unit tests for Prompt 10A NSG tool probe, Brainlife client, and full infra audit."""

from __future__ import annotations

import json

from dyslec.automation import AntigravityExecutionController, BrainlifeClient, NSGRestClient


def test_nsg_list_public_tools_and_brainlife_auth_redaction(monkeypatch, tmp_path):
    class _FakeResp:
        def __init__(self, text: str = "", json_data=None):
            self.text = text
            self._json = json_data

        def raise_for_status(self):
            return None

        def json(self):
            return self._json

    xml_payload = "<tools><tool><toolId>EEGLAB_EXPANSE</toolId></tool><tool><toolId>MRTRIX_EXPANSE</toolId></tool></tools>"
    monkeypatch.setattr("dyslec.automation.clients.requests.get", lambda *a, **kw: _FakeResp(text=xml_payload))
    tools = NSGRestClient().list_public_tools()
    assert tools == ["EEGLAB_EXPANSE", "MRTRIX_EXPANSE"]
    assert "FREESURF_EXPANSE" not in tools

    # Brainlife JWT missing -> AUTHENTICATION_REQUIRED; present -> never exposes JWT token
    bl = BrainlifeClient()
    missing_jwt = tmp_path / "missing.jwt"
    monkeypatch.delenv("BRAINLIFE_JWT", raising=False)
    assert bl.check_auth_and_cli(jwt_path=missing_jwt)["status"] == "AUTHENTICATION_REQUIRED"

    secret_jwt = tmp_path / ".jwt"
    secret_jwt.write_text("SECRET_JWT_SHOULD_NOT_LEAK_XYZ", encoding="utf-8")
    res_auth = bl.check_auth_and_cli(jwt_path=secret_jwt)
    assert res_auth["status"] == "IMPLEMENTED_AND_TESTED"
    assert "SECRET_JWT" not in json.dumps(res_auth)

    monkeypatch.setattr(
        "dyslec.automation.clients.requests.get",
        lambda *a, **kw: _FakeResp(json_data={"apps": [{"_id": "123", "name": "fMRIPrep"}]}),
    )
    apps = bl.query_apps()
    assert len(apps) == 1 and apps[0]["name"] == "fMRIPrep"


def test_controller_doctor_includes_local_system_brainlife_and_freesurfer(tmp_path):
    ctrl = AntigravityExecutionController(
        repo_root=".",
        state_path=tmp_path / "jobs.json",
        log_path=tmp_path / "ctrl.jsonl",
    )
    report = ctrl.check_infrastructure_availability()
    assert "brainlife" in report
    assert "freesurfer_license_configured" in report
    assert "local_system" in report
    sys_info = report["local_system"]
    assert sys_info["cpu_count"] >= 1
    assert "nibabel" in sys_info["packages"]
    assert "fmriprep" in sys_info["neuroimaging_binaries"]
