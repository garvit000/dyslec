"""Antigravity CLI controller for infrastructure audits, ETDD70 protection, and automated jobs."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

_SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from dyslec.automation import AntigravityExecutionController

ETDD70_PROTECTED_FILES: dict[str, tuple[str, str]] = {
    "7A_results": (
        "outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/experiment_results.csv",
        "ced438a7efbd80ef49c832ae2af84ab828788d4a24a1b69034752697c6b6ec57",
    ),
    "7A_splits": (
        "outputs/experiments/etdd70_prompt7a/etdd70/etdd70_prompt7a_main/split_manifest.json",
        "8d307d66bce9949cdd634b79e90acc88ad55158eb6692b068eb52b34d0eab22b",
    ),
    "8A_perm": (
        "outputs/experiments/etdd70_prompt8a/label_permutation_results.csv",
        "b2e4bc3aa3f12d1efca7cced5c8c7e9aa318f90fb12ebd8c646fa69e8917891c",
    ),
    "8A_shap": (
        "outputs/experiments/etdd70_prompt8a/shap_importance_by_fold.csv",
        "f45d2b93e810d3c3d09102d4427c1ad792daedaa838caf7a408a94bab1c50bc4",
    ),
    "8B_boot": (
        "outputs/experiments/etdd70_prompt8b/stat_bootstrap_cis.csv",
        "1299b647716258a826fdf4e0ca8e281f459e770c6639a92b09c3d23f94b3312e",
    ),
    "8B_paired": (
        "outputs/experiments/etdd70_prompt8b/stat_paired_comparisons.csv",
        "73db5abbd389fb92b7d4ce73268fa9970b967203a43e4b172dce4260b5ec47db",
    ),
}


def verify_etdd70_hashes(repo_root: str | Path = ".") -> dict[str, dict[str, str | bool]]:
    """Verify frozen ETDD70 output SHA-256 digests remain bit-identical."""
    root = Path(repo_root)
    results: dict[str, dict[str, str | bool]] = {}
    for key, (rel, expected) in ETDD70_PROTECTED_FILES.items():
        target = root / rel
        if not target.exists():
            results[key] = {"exists": False, "match": False, "actual": ""}
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        results[key] = {"exists": True, "match": actual == expected, "actual_prefix": actual[:16]}
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Inspect GitHub, Kaggle, NSG, container, and local disk readiness")
    sub.add_parser("verify-etdd70", help="Verify frozen ETDD70 artifact SHA-256 digests")
    push_cmd = sub.add_parser("push-github", help="Push main branch to origin/main when explicitly approved")
    push_cmd.add_argument("--confirm-push", action="store_true")

    args = parser.parse_args()
    ctrl = AntigravityExecutionController(repo_root=".")

    if args.command == "doctor":
        payload = {
            "infrastructure": ctrl.check_infrastructure_availability(),
            "etdd70_integrity": verify_etdd70_hashes("."),
            "resumable_jobs": ctrl.list_resumable_jobs(),
        }
        print(json.dumps(payload, indent=2))
    elif args.command == "verify-etdd70":
        res = verify_etdd70_hashes(".")
        print(json.dumps(res, indent=2))
        if not all(v["match"] for v in res.values()):
            raise SystemExit(1)
    elif args.command == "push-github":
        res = ctrl.github.push_main(confirm_push=args.confirm_push)
        print(json.dumps(res, indent=2))
        if res.get("status") == "BLOCKED":
            raise SystemExit(1)


if __name__ == "__main__":
    main()
