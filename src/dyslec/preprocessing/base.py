"""Base preprocessing interfaces, resumable status tracking, and QC schemas."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field


class ParticipantProcessingState(BaseModel):
    """Tracks resumable per-participant preprocessing status."""

    subject_id: str
    status: Literal["completed", "failed", "skipped"]
    updated_at_utc: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class BasePreprocessor(ABC):
    """Abstract base class for configuration-driven, resumable dataset preprocessors."""

    def __init__(self, config: dict[str, Any], status_path: str | Path) -> None:
        self.config = config
        self.status_path = Path(status_path)
        self._states: dict[str, ParticipantProcessingState] = {}
        self._load_status()

    def _load_status(self) -> None:
        if not self.status_path.exists():
            return
        with self.status_path.open("r", encoding="utf-8") as fh:
            raw = json.load(fh)
        for sid, payload in raw.items():
            self._states[sid] = ParticipantProcessingState(**payload)

    def _save_status(self) -> None:
        self.status_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {sid: st.model_dump() for sid, st in sorted(self._states.items())}
        with self.status_path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)

    def is_completed(self, subject_id: str) -> bool:
        st = self._states.get(subject_id)
        return st is not None and st.status == "completed"

    def record_status(
        self,
        subject_id: str,
        status: Literal["completed", "failed", "skipped"],
        error: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self._states[subject_id] = ParticipantProcessingState(
            subject_id=subject_id,
            status=status,
            error=error,
            metadata=metadata or {},
        )
        self._save_status()

    @abstractmethod
    def run(self) -> dict[str, Any]:
        """Execute dataset preprocessing and return a summary dictionary."""
