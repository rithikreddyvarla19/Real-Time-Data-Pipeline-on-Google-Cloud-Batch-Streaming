from __future__ import annotations

import argparse
import logging
from pathlib import Path

from src.config.settings import PipelineConfig
from src.generators.event_generator import write_jsonl as generate_jsonl
from src.lineage.tracker import LineageTracker
from src.monitoring.metrics import PipelineMetrics
from src.quality.validators import validate_event
from src.storage.local_storage import aggregate_analytics, read_jsonl, write_jsonl
from src.transforms.event_transforms import (
    clean_event,
    enrich_event,
    map_to_analytics_row,
)
from src.utils.logging_config import configure_logging

LOGGER = logging.getLogger(__name__)


def run_local_batch(config: PipelineConfig, events: int) -> PipelineMetrics:
    metrics = PipelineMetrics(pipeline_name="local_batch_pipeline")
    metrics.start()
    lineage = LineageTracker()

    raw_file = Path(config.raw_path) / "events.jsonl"
    generate_jsonl(raw_file, events)
    lineage.record(
        "synthetic_ecommerce_stream", "generate_batch_events", str(raw_file), events
    )

    seen: set[str] = set()
    cleaned_rows: list[dict] = []
    dead_letters: list[dict] = []
    for event in read_jsonl(raw_file):
        cleaned = clean_event(event)
        result = validate_event(cleaned, seen, config.anomaly_purchase_threshold)
        if result.is_valid:
            cleaned_rows.append(enrich_event(cleaned))
            metrics.processed_records += 1
        else:
            dead_letters.append({"event": event, "errors": result.errors})
            metrics.rejected_records += 1

    cleaned_file = Path(config.cleaned_path) / "events_cleaned.jsonl"
    curated_file = Path(config.curated_path) / "events_curated.jsonl"
    analytics_file = Path(config.analytics_path) / "hourly_event_metrics.jsonl"
    dead_letter_file = Path(config.dead_letter_path) / "dead_letters.jsonl"

    write_jsonl(cleaned_file, cleaned_rows)
    curated_rows = [map_to_analytics_row(row) for row in cleaned_rows]
    write_jsonl(curated_file, curated_rows)
    write_jsonl(analytics_file, aggregate_analytics(curated_rows))
    write_jsonl(dead_letter_file, dead_letters)

    lineage.record(
        str(raw_file), "clean_validate_enrich", str(cleaned_file), len(cleaned_rows)
    )
    lineage.record(
        str(cleaned_file), "map_curated_schema", str(curated_file), len(curated_rows)
    )
    lineage.record(
        str(curated_file),
        "aggregate_hourly_metrics",
        str(analytics_file),
        len(curated_rows),
    )
    if dead_letters:
        lineage.record(
            str(raw_file),
            "quality_quarantine",
            str(dead_letter_file),
            len(dead_letters),
            status="rejected",
        )

    metrics.finish()
    metrics.export(str(Path(config.analytics_path) / "batch_metrics.json"))
    LOGGER.info(
        "Batch pipeline completed with %s accepted and %s rejected records",
        metrics.processed_records,
        metrics.rejected_records,
    )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/local_config.yaml")
    parser.add_argument("--events", type=int, default=5000)
    args = parser.parse_args()
    configure_logging()
    config = PipelineConfig.from_yaml(args.config)
    run_local_batch(config, args.events)


if __name__ == "__main__":
    main()
