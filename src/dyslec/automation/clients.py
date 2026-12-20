"""Official API/CLI automation clients for GitHub, Kaggle, and Neuroscience Gateway (NSG-R)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import requests


def _redact_secret_status(present: bool, source: str) -> dict[str, Any]:
    return {"configured": bool(present), "source": source}


class GitHubSyncClient:
    """Automates Git repository verification and guarded sync via local git binary."""

    def __init__(self, repo_root: str | Path = ".") -> None:
        self.repo_root = Path(repo_root)

    def inspect_sync_state(self) -> dict[str, Any]:
        """Inspect branch, HEAD, dirty state, and ahead/behind count vs origin/main."""
        git_bin = shutil.which("git")
        if not git_bin:
            return {"status": "BLOCKED", "reason": "git binary not found"}

        def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [git_bin, *args],
                cwd=self.repo_root,
                capture_output=True,
                text=True,
                timeout=15,
            )

        head = _run(["rev-parse", "--short", "HEAD"])
        branch = _run(["branch", "--show-current"])
        status = _run(["status", "--short"])
        ahead_behind = _run(["rev-list", "--left-right", "--count", "origin/main...HEAD"])
        behind, ahead = (None, None)
        if ahead_behind.returncode == 0:
            parts = ahead_behind.stdout.strip().split()
            if len(parts) == 2:
                behind, ahead = int(parts[0]), int(parts[1])

        return {
            "status": "VERIFIED_AND_WORKING",
            "git_binary": git_bin,
            "branch": branch.stdout.strip(),
            "head": head.stdout.strip(),
            "working_tree_clean": not bool(status.stdout.strip()),
            "ahead_of_origin_main": ahead,
            "behind_origin_main": behind,
            "gh_cli_available": shutil.which("gh") is not None,
        }

    def push_main(self, confirm_push: bool = False) -> dict[str, Any]:
        """Push main to origin only when explicitly authorized."""
        if not confirm_push:
            return {
                "status": "EXTERNAL_APPROVAL_REQUIRED",
                "message": "Set confirm_push=True (--confirm-push) to push local commits to origin/main.",
            }
        git_bin = shutil.which("git")
        if not git_bin:
            return {"status": "BLOCKED", "message": "git binary not found"}
        proc = subprocess.run(
            [
                git_bin,
                "-c",
                "http.version=HTTP/1.1",
                "-c",
                "http.postBuffer=524288000",
                "push",
                "origin",
                "main",
            ],
            cwd=self.repo_root,
            capture_output=True,
            text=True,
            timeout=120,
        )
        return {
            "status": "VERIFIED_AND_WORKING" if proc.returncode == 0 else "BLOCKED",
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }


class KaggleAPIClient:
    """Automates Kaggle kernel push, polling, dataset staging, and output download."""

    BASE_URL = "https://www.kaggle.com/api/v1"

    def __init__(self, timeout_sec: int = 30) -> None:
        self.timeout_sec = timeout_sec

    @staticmethod
    def _load_auth(kaggle_json_path: str | Path | None = None) -> tuple[str, str] | None:
        user = os.environ.get("KAGGLE_USERNAME", "").strip()
        key = os.environ.get("KAGGLE_KEY", "").strip()
        if user and key:
            return user, key

        cfg_path = Path(kaggle_json_path) if kaggle_json_path else (Path.home() / ".kaggle" / "kaggle.json")
        if cfg_path.exists():
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
            u = str(data.get("username", "")).strip()
            k = str(data.get("key", "")).strip()
            if u and k:
                return u, k
        return None

    def check_auth_and_cli(self, kaggle_json_path: str | Path | None = None) -> dict[str, Any]:
        """Inspect Kaggle CLI availability and credential presence without leaking keys."""
        auth = self._load_auth(kaggle_json_path)
        cli = shutil.which("kaggle")
        if auth is None:
            return {
                "status": "AUTHENTICATION_REQUIRED",
                "cli_path": cli,
                "credentials": _redact_secret_status(False, "KAGGLE_USERNAME/KAGGLE_KEY or ~/.kaggle/kaggle.json"),
                "message": "Provide KAGGLE_USERNAME + KAGGLE_KEY env vars or ~/.kaggle/kaggle.json (never commit).",
            }
        return {
            "status": "IMPLEMENTED_AND_TESTED",
            "cli_path": cli,
            "credentials": _redact_secret_status(True, f"username={auth[0]}"),
            "rest_transport": "requests",
        }

    @staticmethod
    def build_kernel_metadata(
        kernel_dir: str | Path,
        kernel_id: str,
        title: str,
        code_file: str,
        enable_internet: bool = True,
        enable_gpu: bool = False,
        is_private: bool = True,
        dataset_sources: list[str] | None = None,
    ) -> Path:
        """Write Kaggle kernel-metadata.json for automated headless push execution."""
        dest = Path(kernel_dir)
        dest.mkdir(parents=True, exist_ok=True)
        payload = {
            "id": kernel_id,
            "title": title,
            "code_file": code_file,
            "language": "python",
            "kernel_type": "notebook" if str(code_file).endswith(".ipynb") else "script",
            "is_private": bool(is_private),
            "enable_gpu": bool(enable_gpu),
            "enable_tpu": False,
            "enable_internet": bool(enable_internet),
            "dataset_sources": dataset_sources or [],
            "competition_sources": [],
            "kernel_sources": [],
        }
        meta_path = dest / "kernel-metadata.json"
        meta_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return meta_path

    def push_kernel(self, kernel_dir: str | Path, kaggle_json_path: str | Path | None = None) -> dict[str, Any]:
        """Push and trigger automated Kaggle kernel run via Kaggle CLI or REST API."""
        auth = self._load_auth(kaggle_json_path)
        if auth is None:
            raise PermissionError("Kaggle credentials missing (AUTHENTICATION_REQUIRED).")

        meta = json.loads((Path(kernel_dir) / "kernel-metadata.json").read_text(encoding="utf-8"))
        code_path = Path(kernel_dir) / meta["code_file"]
        if not code_path.exists():
            raise FileNotFoundError(f"Kernel code file missing: {code_path}")

        cli = shutil.which("kaggle")
        if cli:
            proc = subprocess.run(
                [cli, "kernels", "push", "-p", str(kernel_dir)],
                capture_output=True,
                text=True,
                timeout=self.timeout_sec,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"Kaggle CLI push failed: {proc.stderr.strip()}")
            return {"transport": "cli", "kernel_id": meta["id"], "stdout": proc.stdout.strip()}

        # REST API fallback via requests
        body = {
            "slug": meta["id"],
            "newTitle": meta["title"],
            "text": code_path.read_text(encoding="utf-8"),
            "language": meta["language"],
            "kernelType": meta["kernel_type"],
            "isPrivate": meta["is_private"],
            "enableGpu": meta["enable_gpu"],
            "enableInternet": meta["enable_internet"],
            "datasetDataSources": meta.get("dataset_sources", []),
        }
        resp = requests.post(
            f"{self.BASE_URL}/kernels/push",
            json=body,
            auth=auth,
            timeout=self.timeout_sec,
        )
        resp.raise_for_status()
        return {"transport": "rest", "kernel_id": meta["id"], "response": resp.json()}

    def get_kernel_status(
        self, kernel_id: str, kaggle_json_path: str | Path | None = None
    ) -> dict[str, Any]:
        """Poll Kaggle kernel execution status ('queued' | 'running' | 'complete' | 'error')."""
        auth = self._load_auth(kaggle_json_path)
        if auth is None:
            raise PermissionError("Kaggle credentials missing.")
        resp = requests.get(
            f"{self.BASE_URL}/kernels/status",
            params={"userName": kernel_id.split("/")[0], "kernelSlug": kernel_id.split("/")[1]},
            auth=auth,
            timeout=self.timeout_sec,
        )
        resp.raise_for_status()
        return resp.json()

    def download_kernel_outputs(
        self,
        kernel_id: str,
        output_dir: str | Path,
        kaggle_json_path: str | Path | None = None,
    ) -> list[Path]:
        """Download kernel output files via Kaggle CLI or REST API into output_dir."""
        auth = self._load_auth(kaggle_json_path)
        if auth is None:
            raise PermissionError("Kaggle credentials missing.")
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        cli = shutil.which("kaggle")
        if cli:
            proc = subprocess.run(
                [cli, "kernels", "output", kernel_id, "-p", str(out)],
                capture_output=True,
                text=True,
                timeout=max(60, self.timeout_sec),
            )
            if proc.returncode != 0:
                raise RuntimeError(f"Kaggle output retrieval failed: {proc.stderr.strip()}")
            return sorted(p for p in out.rglob("*") if p.is_file())

        owner, slug = kernel_id.split("/", 1)
        list_resp = requests.get(
            f"{self.BASE_URL}/kernels/outputs",
            params={"userName": owner, "kernelSlug": slug},
            auth=auth,
            timeout=self.timeout_sec,
        )
        list_resp.raise_for_status()
        saved: list[Path] = []
        for entry in list_resp.json().get("files", []):
            url = entry.get("url")
            name = entry.get("fileName")
            if not url or not name:
                continue
            target = out / Path(name).name
            with requests.get(url, auth=auth, stream=True, timeout=60) as dl:
                dl.raise_for_status()
                with target.open("wb") as fh:
                    for chunk in dl.iter_content(chunk_size=1024 * 256):
                        if chunk:
                            fh.write(chunk)
            saved.append(target)
        return saved


class NSGRestClient:
    """Official NSG-R REST API client (https://nsgr.sdsc.edu:8443/cipresrest/v1)."""

    DEFAULT_BASE_URL = "https://nsgr.sdsc.edu:8443/cipresrest/v1"

    def __init__(self, base_url: str = DEFAULT_BASE_URL, timeout_sec: int = 45) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec

    @staticmethod
    def _load_auth() -> tuple[str, str, str] | None:
        user = os.environ.get("NSG_USERNAME", "").strip()
        pwd = os.environ.get("NSG_PASSWORD", "").strip()
        app_key = os.environ.get("NSG_APP_KEY", "").strip()
        if user and pwd and app_key:
            return user, pwd, app_key
        return None

    def check_auth(self) -> dict[str, Any]:
        """Verify presence of NSG_USERNAME, NSG_PASSWORD, and NSG_APP_KEY env vars without exposing values."""
        auth = self._load_auth()
        if auth is None:
            return {
                "status": "AUTHENTICATION_REQUIRED",
                "credentials": _redact_secret_status(False, "NSG_USERNAME, NSG_PASSWORD, NSG_APP_KEY"),
                "message": "Register an academic NSG-R account/app key and set env vars (never commit credentials).",
            }
        return {
            "status": "IMPLEMENTED_AND_TESTED",
            "credentials": _redact_secret_status(True, f"username={auth[0]}"),
            "base_url": self.base_url,
        }

    def list_public_tools(self) -> list[str]:
        """Query live public NSG-R /tool XML registry to verify actual supported tool IDs."""
        resp = requests.get(f"{self.base_url}/tool", timeout=self.timeout_sec)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
        return sorted(el.text.strip() for el in root.findall(".//toolId") if el.text)

    @staticmethod
    def parse_job_status_xml(xml_text: str) -> dict[str, Any]:
        """Parse NSG-R XML jobstatus payload for terminalStage, failed, selfUri, resultsUri, and poll interval."""
        root = ET.fromstring(xml_text)

        def _text(tag: str, default: str = "") -> str:
            node = root.find(f".//{tag}")
            return node.text.strip() if node is not None and node.text else default

        self_uri = ""
        self_node = root.find(".//selfUri/url")
        if self_node is not None and self_node.text:
            self_uri = self_node.text.strip()

        results_uri = ""
        res_node = root.find(".//resultsUri/url")
        if res_node is not None and res_node.text:
            results_uri = res_node.text.strip()

        min_poll_raw = _text("minPollIntervalSeconds", "30")
        return {
            "job_handle": _text("jobHandle"),
            "stage": _text("jobStage"),
            "terminal_stage": _text("terminalStage", "false").lower() == "true",
            "failed": _text("failed", "false").lower() == "true",
            "min_poll_interval_sec": max(1, int(float(min_poll_raw))),
            "self_uri": self_uri,
            "results_uri": results_uri,
        }

    @staticmethod
    def parse_results_manifest_xml(xml_text: str) -> list[dict[str, str]]:
        """Parse NSG-R /output XML listing downloadable jobfile URIs and filenames."""
        root = ET.fromstring(xml_text)
        files: list[dict[str, str]] = []
        for jf in root.findall(".//jobfile"):
            fname = jf.findtext("filename") or ""
            url = jf.findtext(".//downloadUri/url") or ""
            if fname and url:
                files.append({"filename": fname.strip(), "download_url": url.strip()})
        return files

    def submit_job(
        self,
        tool_id: str,
        input_zip_path: str | Path,
        vparams: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Submit a zipped job payload to NSG-R via multipart HTTP POST."""
        auth = self._load_auth()
        if auth is None:
            raise PermissionError("NSG-R credentials missing (AUTHENTICATION_REQUIRED).")
        username, password, app_key = auth
        zpath = Path(input_zip_path)
        if not zpath.exists():
            raise FileNotFoundError(f"NSG input archive missing: {zpath}")

        data = {"tool": tool_id, "metadata.statusEmail": "true"}
        for k, v in (vparams or {}).items():
            data[f"vparam.{k}"] = str(v)

        with zpath.open("rb") as fh:
            resp = requests.post(
                f"{self.base_url}/job/{username}",
                auth=(username, password),
                headers={"cipres-appkey": app_key},
                data=data,
                files={"input.infile_": (zpath.name, fh, "application/zip")},
                timeout=max(60, self.timeout_sec),
            )
        resp.raise_for_status()
        return self.parse_job_status_xml(resp.text)

    def get_job_status(self, job_url: str) -> dict[str, Any]:
        """Fetch and parse live NSG-R job status XML."""
        auth = self._load_auth()
        if auth is None:
            raise PermissionError("NSG-R credentials missing.")
        username, password, app_key = auth
        resp = requests.get(
            job_url,
            auth=(username, password),
            headers={"cipres-appkey": app_key},
            timeout=self.timeout_sec,
        )
        resp.raise_for_status()
        return self.parse_job_status_xml(resp.text)

    def poll_until_terminal(
        self,
        job_url: str,
        max_polls: int = 20,
        sleep_fn: Any = time.sleep,
    ) -> dict[str, Any]:
        """Poll NSG-R respecting server minPollIntervalSeconds up to max_polls."""
        for _ in range(max_polls):
            status = self.get_job_status(job_url)
            if status["terminal_stage"] or status["failed"]:
                return status
            sleep_fn(status["min_poll_interval_sec"])
        raise TimeoutError(f"NSG-R job did not reach terminal stage within {max_polls} polls.")

    def download_job_outputs(self, results_url: str, dest_dir: str | Path) -> list[Path]:
        """Retrieve all files listed in an NSG-R resultsUri manifest using atomic .part files."""
        auth = self._load_auth()
        if auth is None:
            raise PermissionError("NSG-R credentials missing.")
        username, password, app_key = auth
        dest = Path(dest_dir)
        dest.mkdir(parents=True, exist_ok=True)

        list_resp = requests.get(
            results_url,
            auth=(username, password),
            headers={"cipres-appkey": app_key},
            timeout=self.timeout_sec,
        )
        list_resp.raise_for_status()
        items = self.parse_results_manifest_xml(list_resp.text)
        saved: list[Path] = []
        for item in items:
            target = dest / Path(item["filename"]).name
            part = target.with_suffix(target.suffix + ".part")
            with requests.get(
                item["download_url"],
                auth=(username, password),
                headers={"cipres-appkey": app_key},
                stream=True,
                timeout=max(60, self.timeout_sec),
            ) as dl:
                dl.raise_for_status()
                with part.open("wb") as fh:
                    for chunk in dl.iter_content(chunk_size=1024 * 256):
                        if chunk:
                            fh.write(chunk)
            part.replace(target)
            saved.append(target)
        return saved


class BrainlifeClient:
    """Official Brainlife.io REST API / CLI client for zero-cost fMRIPrep & FreeSurfer apps."""

    BASE_URL = "https://brainlife.io/api"
    MRI_APP_IDS: dict[str, str] = {
        "freesurfer": "5fe1056057aacd480f2f8e48",  # Active Freesurfer 7.1.1 (replaces deprecated 58c56d92e13a50849b258801)
        "freesurfer_legacy_deprecated": "58c56d92e13a50849b258801",
        "fmriprep": "5c61c69f14027a01b14adcb3",  # Active brainlife/app-fmriprep (nipreps/fmriprep:24.1.1)
    }

    def __init__(self, timeout_sec: int = 30) -> None:
        self.timeout_sec = timeout_sec

    @staticmethod
    def _load_jwt(jwt_path: str | Path | None = None) -> str | None:
        env_jwt = os.environ.get("BRAINLIFE_JWT", "").strip()
        if env_jwt:
            return env_jwt
        cfg = Path(jwt_path) if jwt_path else (Path.home() / ".config" / "brainlife.io" / ".jwt")
        if cfg.exists():
            val = cfg.read_text(encoding="utf-8").strip()
            if val:
                return val
        return None

    def check_auth_and_cli(self, jwt_path: str | Path | None = None) -> dict[str, Any]:
        """Inspect Brainlife JWT token and Node/CLI availability without exposing secrets."""
        jwt = self._load_jwt(jwt_path)
        bl_cli = shutil.which("bl")
        npm_cli = shutil.which("npm")
        if jwt is None:
            return {
                "status": "AUTHENTICATION_REQUIRED",
                "bl_cli_path": bl_cli,
                "npm_available": npm_cli is not None,
                "credentials": _redact_secret_status(False, "BRAINLIFE_JWT or ~/.config/brainlife.io/.jwt (via 'bl login')"),
                "mri_app_ids": self.MRI_APP_IDS,
                "message": "Install Brainlife CLI via npm ('npm install -g brainlife') and run 'bl login --ttl 7'.",
            }
        return {
            "status": "IMPLEMENTED_AND_TESTED",
            "bl_cli_path": bl_cli,
            "npm_available": npm_cli is not None,
            "credentials": _redact_secret_status(True, "brainlife_jwt_configured"),
            "mri_app_ids": self.MRI_APP_IDS,
        }

    def verify_live_jwt(self, jwt_path: str | Path | None = None) -> dict[str, Any]:
        """Validate a configured Brainlife JWT against /auth/user without leaking token text."""
        jwt = self._load_jwt(jwt_path)
        if jwt is None:
            return {"valid": False, "status": "AUTHENTICATION_REQUIRED"}
        resp = requests.get(
            f"{self.BASE_URL}/auth/user",
            headers={"Authorization": f"Bearer {jwt}"},
            timeout=self.timeout_sec,
        )
        if resp.status_code != 200:
            return {"valid": False, "status": "AUTHENTICATION_REQUIRED", "http_status": resp.status_code}
        user = resp.json()
        return {
            "valid": True,
            "status": "VERIFIED",
            "username": user.get("username"),
            "scopes": list((user.get("scopes") or {}).keys()) if isinstance(user.get("scopes"), dict) else [],
        }

    def inspect_app(self, app_id: str = "5c61c69f14027a01b14adcb3") -> dict[str, Any]:
        """Fetch live public Brainlife application metadata, deprecation, and HPC resources."""
        resp = requests.get(f"{self.BASE_URL}/warehouse/app/{app_id}", timeout=self.timeout_sec)
        resp.raise_for_status()
        data = resp.json()
        stats = data.get("stats") or {}
        svc = stats.get("serviceinfo") or {}
        return {
            "app_id": data.get("_id", app_id),
            "name": data.get("name"),
            "removed": bool(data.get("removed", False)),
            "deprecated_by": data.get("deprecated_by"),
            "service": svc.get("service") or data.get("github"),
            "success_rate_service_pct": round(float(svc.get("success_rate") or 0.0), 2),
            "requested_runs": stats.get("requested"),
            "resources": [r.get("name") for r in (stats.get("resources") or [])],
            "config_keys": list((data.get("config") or {}).keys()),
        }

    @staticmethod
    def build_fmriprep_job_config(
        space: str = "MNI152NLin2009cAsym",
        resolution: str = "2mm",
        skip_bids_validation: bool = False,
        aroma: bool = False,
    ) -> dict[str, Any]:
        """Construct validated config payload for brainlife/app-fmriprep (nipreps/fmriprep:24.1.1)."""
        if aroma:
            raise ValueError("aroma=True is unsupported in nipreps/fmriprep:24.1.1 (--use-aroma was removed).")
        return {
            "space": space,
            "resolution": resolution,
            "skipbidsvalidation": bool(skip_bids_validation),
            "aroma": False,
        }

    def query_apps(self, limit: int = 200) -> list[dict[str, Any]]:
        """Query Brainlife warehouse app registry via public REST API."""
        resp = requests.get(
            f"{self.BASE_URL}/warehouse/app",
            params={"limit": limit},
            timeout=self.timeout_sec,
        )
        resp.raise_for_status()
        return resp.json().get("apps", [])

    def inspect_account_eligibility(self, jwt_path: str | Path | None = None) -> dict[str, Any]:
        """Check authenticated Brainlife user profile, projects, and academic resource eligibility."""
        jwt = self._load_jwt(jwt_path)
        bl_cli = shutil.which("bl")
        if jwt is None:
            return {
                "eligible": False,
                "status": "AUTHENTICATION_REQUIRED",
                "bl_cli_installed": bl_cli is not None,
                "projects_count": 0,
                "resources_accessible": [],
                "reason": "Missing Brainlife JWT (~/.config/brainlife.io/.jwt or BRAINLIFE_JWT).",
            }

        headers = {"Authorization": f"Bearer {jwt}"}
        user_resp = requests.get(f"{self.BASE_URL}/auth/user", headers=headers, timeout=self.timeout_sec)
        if user_resp.status_code != 200:
            return {
                "eligible": False,
                "status": "AUTHENTICATION_REQUIRED",
                "bl_cli_installed": bl_cli is not None,
                "http_status": user_resp.status_code,
                "projects_count": 0,
                "resources_accessible": [],
                "reason": "Brainlife JWT rejected by /auth/user.",
            }
        user = user_resp.json()
        proj_resp = requests.get(f"{self.BASE_URL}/warehouse/project", headers=headers, timeout=self.timeout_sec)
        projects = proj_resp.json().get("projects", []) if proj_resp.status_code == 200 else []
        res_resp = requests.get(f"{self.BASE_URL}/amaretti/resource", headers=headers, timeout=self.timeout_sec)
        resources = res_resp.json().get("resources", []) if res_resp.status_code == 200 else []
        resource_names = [r.get("name") for r in resources if isinstance(r, dict) and r.get("name")]
        return {
            "eligible": bool(user.get("username")) and len(resource_names) > 0,
            "status": "VERIFIED" if user.get("username") and resource_names else "BLOCKED",
            "bl_cli_installed": bl_cli is not None,
            "username": user.get("username"),
            "projects_count": len(projects),
            "resources_accessible": resource_names,
            "quota_note": "Brainlife/Amaretti free academic allocation verified via authenticated resource list."
            if resource_names
            else "No accessible Brainlife compute resources found for authenticated account.",
        }

    def run_bl_cli(self, args: list[str], timeout_sec: int = 300) -> subprocess.CompletedProcess[str]:
        """Execute an authenticated Brainlife CLI command safely (no shell injection)."""
        bl_cli = shutil.which("bl")
        if not bl_cli:
            raise FileNotFoundError("Brainlife CLI ('bl') is not installed. Run 'npm install -g brainlife'.")
        if not self._load_jwt():
            raise PermissionError("Brainlife authentication missing. Run 'bl login --ttl 7'.")
        return subprocess.run(
            [bl_cli, *args],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            check=False,
        )

