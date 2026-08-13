from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class PipelineMetrics:
    pipeline_name: str
    processed_records: int = 0
    failed_records: int = 0
    rejected_records: int = 0
    started_at_epoch: float = 0
    completed_at_epoch: float = 0

    def start(self) -> None:
        self.started_at_epoch = time.time()

    def finish(self) -> None:
        self.completed_at_epoch = time.time()

    @property
    def latency_seconds(self) -> float:
        if not self.started_at_epoch or not self.completed_at_epoch:
            return 0.0
        return round(self.completed_at_epoch - self.started_at_epoch, 3)

    def export(self, path: str) -> Path:
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        payload = asdict(self) | {
            "latency_seconds": self.latency_seconds,
            "health": "healthy" if self.failed_records == 0 else "degraded",
        }
        output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return output_path
