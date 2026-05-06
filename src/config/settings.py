from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


@dataclass(frozen=True)
class PipelineConfig:
    """Runtime configuration for local and GCP execution modes."""

    mode: str
    project_id: str
    region: str
    raw_path: str
    cleaned_path: str
    curated_path: str
    analytics_path: str
    dead_letter_path: str
    pubsub_topic: str
    pubsub_subscription: str
    bigquery_dataset: str
    postgres_dsn: str
    window_minutes: int
    anomaly_purchase_threshold: float

    @classmethod
    def from_yaml(cls, path: str | Path) -> "PipelineConfig":
        load_dotenv()
        with Path(path).open("r", encoding="utf-8") as handle:
            payload: dict[str, Any] = yaml.safe_load(handle)
        return cls(**payload)

