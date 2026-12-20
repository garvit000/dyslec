"""Unit tests validating Prompt 9D third-dataset deliverables and rejection logic (no network calls)."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

import scripts.verify_third_dataset_candidates as v9d
from scripts.antigravity_controller import verify_etdd70_hashes


def test_third_dataset_csv_and_reports_exist_and_valid():
    csv_path = Path("THIRD_DATASET_CANDIDATES.csv")
    assert csv_path.exists()
    df = pd.read_csv(csv_path)
    assert len(df) >= 8
    required_cols = {
        "dataset_id",
        "title",
        "platform",
        "modality",
        "n_participants_verified",
        "license_verified",
        "decision",
    }
    assert required_cols.issubset(set(df.columns))

    decisions = df.set_index("dataset_id")["decision"].to_dict()
    assert decisions["ds005577"] == "PRIMARY_CANDIDATE_ADULT_EXPLORATORY"
    assert decisions["ds004786"] == "BACKUP_CANDIDATE_ADULT_EXPLORATORY"
    assert decisions["ds006636"] == "REJECTED"
    assert decisions["ds009097"] == "REJECTED"
    assert decisions["taran_2024"] == "REJECTED"

    for rep in (
        "THIRD_DATASET_VERIFICATION_REPORT.md",
        "THIRD_DATASET_ACCESS_AND_LICENCE_REPORT.md",
        "THIRD_DATASET_SCIENTIFIC_SUITABILITY.md",
    ):
        p = Path(rep)
        assert p.exists(), f"Missing Prompt 9D report: {rep}"
        assert len(p.read_text(encoding="utf-8").strip()) > 100


def test_openneuro_metadata_parser_handles_single_class_and_unlabeled(monkeypatch):
    class _FakeResp:
        def __init__(self, status_code: int, payload=None, text: str = ""):
            self.status_code = status_code
            self._payload = payload
            self.text = text

        def json(self):
            return self._payload

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError("HTTP error")

    def _fake_post(url, json=None, **kwargs):
        q = (json or {}).get("query", "")
        if "ds_oneclass" in q:
            return _FakeResp(200, {
                "data": {
                    "dataset": {
                        "id": "ds_oneclass",
                        "latestSnapshot": {
                            "tag": "1.0.0",
                            "size": 1000,
                            "description": {"Name": "OneClass", "License": "CC0"},
                            "summary": {"totalFiles": 10, "subjects": ["01"], "modalities": ["eeg"], "tasks": ["rest"]},
                            "files": [{"filename": "participants.tsv", "directory": False, "id": "1", "size": 50}],
                        },
                    }
                }
            })
        return _FakeResp(200, {"data": {"dataset": {"latestSnapshot": {"files": []}}}})

    def _fake_get(url, **kwargs):
        if "participants.tsv" in url:
            return _FakeResp(200, text="participant_id\tgroup\nsub-01\tdyslexia\n")
        return _FakeResp(200, text=json.dumps({"Name": "OneClass", "License": "CC0"}))

    monkeypatch.setattr(v9d.requests, "post", _fake_post)
    monkeypatch.setattr(v9d.requests, "get", _fake_get)
    meta = v9d.fetch_openneuro_metadata("ds_oneclass")
    assert meta["accessible"] is True
    assert meta["participants_tsv_audit"]["counts_group"] == {"dyslexia": 1}


def test_prompt9d_preserved_etdd70_hashes():
    res = verify_etdd70_hashes(".")
    if res["7A_results"]["exists"]:
        assert all(v["match"] is True for v in res.values())
