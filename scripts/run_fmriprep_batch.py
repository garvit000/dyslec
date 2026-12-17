"""Portable resumable batch script for ds003126 fMRIPrep execution on HPC/Cloud."""

from __future__ import annotations

import argparse
from pathlib import Path

from dyslec.config import load_environment_config
from dyslec.preprocessing.fmriprep_runner import (
    FMRIPrepSpec,
    PortableFMRIPrepBatchRunner,
    select_eligible_participants,
)
from dyslec.preprocessing.storage import StorageManager


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", default="configs/environments/hpc.yaml", help="Environment YAML")
    parser.add_argument("--runtime", choices=("docker", "apptainer"), default="apptainer")
    parser.add_argument("--include-spd", action="store_true", help="Include exploratory SpD participants")
    parser.add_argument("--limit", type=int, default=None, help="Max participants for this batch")
    parser.add_argument("--execute", action="store_true", help="Actually invoke containers (default: dry-run)")
    args = parser.parse_args()

    env_cfg = load_environment_config(args.env)
    elig_csv = Path(env_cfg.manifests_dir) / "ds003126_participant_eligibility.csv"
    subjects = select_eligible_participants(
        elig_csv, include_exploratory_spd=args.include_spd, limit=args.limit
    )

    spec = FMRIPrepSpec(
        runtime=args.runtime,
        bids_dir=Path(env_cfg.raw_data_dir) / "ds003126",
        derivatives_dir=Path(env_cfg.processed_data_dir) / "ds003126" / "fmriprep",
        work_dir=Path(env_cfg.temp_work_dir) / "fmriprep_batch",
        nthreads=env_cfg.max_cpus,
        omp_nthreads=max(1, env_cfg.max_cpus // 2),
        mem_mb=int(env_cfg.max_ram_gb * 1000),
    )
    storage = StorageManager(
        protected_paths=[env_cfg.raw_data_dir, env_cfg.manifests_dir, env_cfg.processed_data_dir],
        allowed_temp_dirs=[env_cfg.temp_work_dir],
        min_free_reserve_gb=env_cfg.min_free_disk_gb,
    )
    runner = PortableFMRIPrepBatchRunner(spec=spec, storage_manager=storage)
    res = runner.run_batch(subjects, dry_run=not args.execute)
    print(f"Batch entries ({len(res)}): first={res[:2]}")


if __name__ == "__main__":
    main()
