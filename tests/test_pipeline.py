from pathlib import Path

from src.config.settings import PipelineConfig
from src.pipelines.batch_pipeline import run_local_batch
from src.pipelines.streaming_pipeline import run_local_streaming


def _config(tmp_path: Path) -> PipelineConfig:
    return PipelineConfig(
        mode="local",
        project_id="test",
        region="us-central1",
        raw_path=str(tmp_path / "raw"),
        cleaned_path=str(tmp_path / "cleaned"),
        curated_path=str(tmp_path / "curated"),
        analytics_path=str(tmp_path / "analytics"),
        dead_letter_path=str(tmp_path / "raw"),
        pubsub_topic="local-topic",
        pubsub_subscription="local-sub",
        bigquery_dataset="local_dataset",
        postgres_dsn="postgresql://localhost/test",
        window_minutes=5,
        anomaly_purchase_threshold=5000,
    )


def test_batch_pipeline_writes_outputs(tmp_path):
    metrics = run_local_batch(_config(tmp_path), events=50)
    assert metrics.processed_records > 0
    assert (tmp_path / "analytics" / "hourly_event_metrics.jsonl").exists()
    assert (tmp_path / "analytics" / "batch_metrics.json").exists()


def test_streaming_pipeline_writes_outputs(tmp_path):
    metrics = run_local_streaming(_config(tmp_path), events=50, micro_batch_size=10)
    assert metrics.processed_records > 0
    assert (tmp_path / "analytics" / "streaming_window_metrics.jsonl").exists()
    assert (tmp_path / "analytics" / "streaming_metrics.json").exists()

