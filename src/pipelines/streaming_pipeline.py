from __future__ import annotations

import argparse
import logging
from pathlib import Path

from src.config.settings import PipelineConfig
from src.generators.event_generator import generate_events
from src.lineage.tracker import LineageTracker
from src.monitoring.metrics import PipelineMetrics
from src.quality.validators import validate_event
from src.storage.local_storage import aggregate_analytics, write_jsonl
from src.transforms.event_transforms import (
    clean_event,
    enrich_event,
    map_to_analytics_row,
)
from src.utils.logging_config import configure_logging

LOGGER = logging.getLogger(__name__)


def run_local_streaming(
    config: PipelineConfig, events: int, micro_batch_size: int
) -> PipelineMetrics:
    """Simulate Pub/Sub micro-batches and Beam-style fixed-window aggregation locally."""

    metrics = PipelineMetrics(pipeline_name="local_streaming_micro_batch_pipeline")
    metrics.start()
    lineage = LineageTracker()
    seen: set[str] = set()
    all_curated: list[dict] = []
    dead_letters: list[dict] = []
    batch: list[dict] = []

    for event in generate_events(events):
        batch.append(event)
        if len(batch) >= micro_batch_size:
            _process_micro_batch(
                batch, config, seen, all_curated, dead_letters, metrics
            )
            batch = []
    if batch:
        _process_micro_batch(batch, config, seen, all_curated, dead_letters, metrics)

    curated_file = Path(config.curated_path) / "streaming_curated_events.jsonl"
    analytics_file = Path(config.analytics_path) / "streaming_window_metrics.jsonl"
    dead_letter_file = Path(config.dead_letter_path) / "streaming_dead_letters.jsonl"
    write_jsonl(curated_file, all_curated)
    write_jsonl(analytics_file, aggregate_analytics(all_curated))
    write_jsonl(dead_letter_file, dead_letters)
    lineage.record(
        config.pubsub_topic,
        "micro_batch_beam_windowing",
        str(curated_file),
        len(all_curated),
    )
    lineage.record(
        str(curated_file), "windowed_aggregation", str(analytics_file), len(all_curated)
    )
    metrics.finish()
    metrics.export(str(Path(config.analytics_path) / "streaming_metrics.json"))
    LOGGER.info(
        "Streaming simulation completed with %s accepted and %s rejected records",
        metrics.processed_records,
        metrics.rejected_records,
    )
    return metrics


def _process_micro_batch(
    batch: list[dict],
    config: PipelineConfig,
    seen: set[str],
    curated: list[dict],
    dead_letters: list[dict],
    metrics: PipelineMetrics,
) -> None:
    for event in batch:
        cleaned = clean_event(event)
        result = validate_event(cleaned, seen, config.anomaly_purchase_threshold)
        if result.is_valid:
            curated.append(map_to_analytics_row(enrich_event(cleaned)))
            metrics.processed_records += 1
        else:
            dead_letters.append({"event": event, "errors": result.errors})
            metrics.rejected_records += 1


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/local_config.yaml")
    parser.add_argument("--events", type=int, default=1000)
    parser.add_argument("--micro-batch-size", type=int, default=100)
    args = parser.parse_args()
    configure_logging()
    config = PipelineConfig.from_yaml(args.config)
    run_local_streaming(config, args.events, args.micro_batch_size)


if __name__ == "__main__":
    main()
