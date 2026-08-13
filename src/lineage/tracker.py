from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path


class LineageTracker:
    """Append-only lineage tracker for local runs and audit exports."""

    def __init__(self, output_path: str = "data/analytics/lineage.jsonl") -> None:
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

    def record(
        self,
        source: str,
        process: str,
        target: str,
        record_count: int,
        status: str = "success",
    ) -> None:
        payload = {
            "event_time": datetime.now(UTC).isoformat(),
            "source": source,
            "process": process,
            "target": target,
            "record_count": record_count,
            "status": status,
        }
        with self.output_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")
