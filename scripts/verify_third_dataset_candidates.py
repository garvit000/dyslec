"""Automated metadata-only verification of third dataset candidates (no large raw downloads)."""

from __future__ import annotations

import io
import json
import urllib.parse
from pathlib import Path
from typing import Any

import pandas as pd
import requests

OPENNEURO_CANDIDATES: tuple[str, ...] = (
    "ds006636",
    "ds005577",
    "ds004786",
    "ds005341",
    "ds009097",
    "ds003604",
)
FIGSHARE_COLLECTION_ID = 3521379
MENDELEY_DATASET_ID = "7j7n2r2zcm"


def fetch_openneuro_metadata(dataset_id: str, timeout: int = 30) -> dict[str, Any]:
    """Query OpenNeuro CRN GraphQL + tiny dataset_description.json and participants.tsv."""
    q = f'''
    {{
      dataset(id: "{dataset_id}") {{
        id
        latestSnapshot {{
          tag
          size
          description {{
            Name
            License
            DatasetDOI
          }}
          summary {{
            totalFiles
            subjects
            modalities
            tasks
          }}
        }}
      }}
    }}
    '''
    resp = requests.post(
        "https://openneuro.org/crn/graphql",
        json={"query": q},
        headers={"User-Agent": "dyslec-prompt9d-audit/1.0"},
        timeout=timeout,
    )
    resp.raise_for_status()
    payload = resp.json()
    ds = (payload.get("data") or {}).get("dataset")
    if not ds or not ds.get("latestSnapshot"):
        return {"dataset_id": dataset_id, "accessible": False, "error": "Snapshot unavailable"}

    snap = ds["latestSnapshot"]
    tag = snap["tag"]
    desc = snap.get("description") or {}
    summary = snap.get("summary") or {}

    def _fetch_crn_text(rel_path: str) -> str | None:
        crn_path = urllib.parse.quote(rel_path.replace("/", ":"), safe=":")
        url = f"https://openneuro.org/crn/datasets/{dataset_id}/snapshots/{tag}/files/{crn_path}"
        r = requests.get(url, headers={"User-Agent": "dyslec-prompt9d-audit/1.0"}, timeout=timeout)
        return r.text if r.status_code == 200 else None

    part_text = _fetch_crn_text("participants.tsv")
    desc_text = _fetch_crn_text("dataset_description.json")
    raw_desc = json.loads(desc_text) if desc_text else {}

    # Inspect non-subject root entries and phenotype/ directory if present (metadata-only)
    root_q = f'{{ dataset(id: "{dataset_id}") {{ latestSnapshot {{ files {{ id filename size directory }} }} }} }}'
    root_files = (
        requests.post("https://openneuro.org/crn/graphql", json={"query": root_q}, timeout=timeout)
        .json()
        .get("data", {})
        .get("dataset", {})
        .get("latestSnapshot", {})
        .get("files", [])
    )
    non_subj = [f["filename"] for f in root_files if not str(f["filename"]).startswith("sub-")]
    phen_files: list[str] = []
    for f in root_files:
        if f["filename"] == "phenotype" and f["directory"]:
            pq = f'{{ dataset(id: "{dataset_id}") {{ latestSnapshot {{ files(tree: "{f["id"]}") {{ filename size }} }} }} }}'
            pf = (
                requests.post("https://openneuro.org/crn/graphql", json={"query": pq}, timeout=timeout)
                .json()
                .get("data", {})
                .get("dataset", {})
                .get("latestSnapshot", {})
                .get("files", [])
            )
            phen_files = [str(x["filename"]) for x in pf]

    group_info: dict[str, Any] = {"non_subject_root_files": non_subj, "phenotype_files": phen_files}
    if part_text:
        df = pd.read_csv(io.StringIO(part_text), sep="\t")
        group_info["n_rows_participants_tsv"] = int(len(df))
        group_info["columns"] = [str(c) for c in df.columns]
        for col in df.columns:
            low = col.lower()
            if any(tok in low for tok in ("group", "diag", "dyslex", "reading", "status", "class")):
                vc = df[col].fillna("NA").astype(str).value_counts().to_dict()
                group_info[f"counts_{col}"] = {str(k): int(v) for k, v in vc.items()}
            if low == "age":
                ages = pd.to_numeric(df[col], errors="coerce").dropna()
                if not ages.empty:
                    group_info["age_min"] = float(ages.min())
                    group_info["age_max"] = float(ages.max())
                    group_info["age_mean"] = round(float(ages.mean()), 2)

    subjects_list = summary.get("subjects") or []
    return {
        "dataset_id": dataset_id,
        "accessible": True,
        "tag": tag,
        "name": raw_desc.get("Name") or desc.get("Name"),
        "license": raw_desc.get("License") or desc.get("License"),
        "doi": raw_desc.get("DatasetDOI") or desc.get("DatasetDOI"),
        "size_gb": round(float(snap.get("size") or 0) / (1024**3), 3),
        "total_files": summary.get("totalFiles"),
        "summary_n_subjects": len(subjects_list),
        "modalities": summary.get("modalities") or [],
        "tasks": summary.get("tasks") or [],
        "participants_tsv_audit": group_info,
    }


def search_zenodo_dyslexia(timeout: int = 30) -> list[dict[str, Any]]:
    """Query Zenodo REST API for open dyslexia datasets (metadata only)."""
    resp = requests.get(
        "https://zenodo.org/api/records",
        params={"q": "dyslexia dataset", "type": "dataset", "size": 10},
        timeout=timeout,
    )
    if resp.status_code != 200:
        return [{"accessible": False, "status_code": resp.status_code}]
    hits = (resp.json().get("hits") or {}).get("hits") or []
    out: list[dict[str, Any]] = []
    for h in hits:
        meta = h.get("metadata") or {}
        files = h.get("files") or []
        total_mb = round(sum(int(f.get("size") or 0) for f in files) / (1024**2), 2)
        out.append({
            "zenodo_id": h.get("id"),
            "doi": h.get("doi"),
            "title": meta.get("title"),
            "access_right": meta.get("access_right"),
            "license": (meta.get("license") or {}).get("id"),
            "n_files": len(files),
            "total_mb": total_mb,
        })
    return out


def fetch_figshare_collection(collection_id: int = FIGSHARE_COLLECTION_ID, timeout: int = 30) -> dict[str, Any]:
    """Inspect Figshare collection metadata & articles without downloading payload archives."""
    base = f"https://api.figshare.com/v2/collections/{collection_id}"
    c_resp = requests.get(base, timeout=timeout)
    if c_resp.status_code != 200:
        return {"collection_id": collection_id, "accessible": False, "status_code": c_resp.status_code}
    col = c_resp.json()
    a_resp = requests.get(f"{base}/articles", params={"page_size": 25}, timeout=timeout)
    articles = a_resp.json() if a_resp.status_code == 200 else []
    total_size = 0
    article_details: list[dict[str, Any]] = []
    for art in articles:
        art_id = art.get("id")
        if art_id:
            d_resp = requests.get(f"https://api.figshare.com/v2/articles/{art_id}", timeout=timeout)
            if d_resp.status_code == 200:
                detail = d_resp.json()
                files = detail.get("files") or []
                total_size += sum(int(f.get("size") or 0) for f in files)
                article_details.append({
                    "id": art_id,
                    "title": detail.get("title"),
                    "license": detail.get("license"),
                    "doi": detail.get("doi"),
                    "files": [{"name": f.get("name"), "size_bytes": f.get("size")} for f in files],
                })
    return {
        "collection_id": collection_id,
        "accessible": True,
        "title": col.get("title"),
        "doi": col.get("doi"),
        "n_articles": len(articles),
        "article_details": article_details,
        "total_mb": round(total_size / (1024**2), 2),
    }


def fetch_mendeley_dataset(dataset_id: str = MENDELEY_DATASET_ID, version: int = 3, timeout: int = 30) -> dict[str, Any]:
    """Inspect Mendeley Data public API metadata without downloading large files."""
    url = f"https://data.mendeley.com/api/datasets/{dataset_id}?version={version}"
    resp = requests.get(url, headers={"Accept": "application/json"}, timeout=timeout)
    if resp.status_code != 200:
        return {"dataset_id": dataset_id, "accessible": False, "status_code": resp.status_code}
    data = resp.json()
    files = data.get("files") or []
    total_bytes = sum(int(f.get("size") or 0) for f in files)
    lic = (data.get("license") or {}).get("short_name") or (data.get("license") or {}).get("name")
    return {
        "dataset_id": dataset_id,
        "accessible": True,
        "name": data.get("name"),
        "doi": data.get("doi"),
        "license": lic,
        "n_files": len(files),
        "total_mb": round(total_bytes / (1024**2), 2),
    }


def run_all_checks(output_json: str | Path | None = None) -> dict[str, Any]:
    """Run metadata-only checks across all remote API candidates."""
    results = {
        "openneuro": [fetch_openneuro_metadata(ds_id) for ds_id in OPENNEURO_CANDIDATES],
        "figshare_benfatto_2016": fetch_figshare_collection(FIGSHARE_COLLECTION_ID),
        "zenodo_search": search_zenodo_dyslexia(),
        "mendeley_ld_eeg": fetch_mendeley_dataset(MENDELEY_DATASET_ID, version=3),
    }
    if output_json is not None:
        dest = Path(output_json)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def main() -> None:
    res = run_all_checks(output_json="outputs/datasets/prompt9d_metadata_audit.json")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
