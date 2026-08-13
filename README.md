# Real-Time Data Pipeline on Google Cloud (Batch & Streaming)

Reference implementation of batch and streaming event processing with a runnable local mode and Google Cloud deployment boundaries.

## Constraints and trade-offs

- Local storage simulates cloud services but does not reproduce Pub/Sub ordering or Dataflow retry behavior.
- Event deduplication is in-memory in local mode and resets between processes.
- Terraform requires project-specific IAM review, quotas, and cost controls before use.

## Project Overview

This repository implements an end-to-end ecommerce clickstream data platform that ingests high-volume timestamped events, validates and enriches them, moves them through raw, cleaned, curated, and analytics layers, and publishes query-ready datasets for product and growth analytics.

The project supports two modes:

- **Local mode:** Runs on a laptop with Docker Compose, PostgreSQL, JSONL storage, and Python pipeline runners that simulate Pub/Sub, BigQuery, Cloud SQL, Cloud Storage, and Dataflow concepts.
- **GCP production mode:** Provides Apache Beam `DataflowRunner` support, Pub/Sub configuration, BigQuery schemas, Cloud SQL/PostgreSQL schema, Cloud Storage layout, service account examples, and Terraform infrastructure templates.

## Business Problem

Modern ecommerce teams need timely insight into customer behavior: conversion funnels, product engagement, revenue trends, device performance, and data quality issues. This project shows how to build a scalable cloud-native pipeline that converts raw event streams into trusted analytics assets while preserving lineage, observability, and operational controls.

## Architecture

```mermaid
flowchart LR
  A["Synthetic ecommerce event generator"] --> B["Pub/Sub topic or local micro-batch queue"]
  A --> C["GCS raw bucket or local raw files"]
  B --> D["Apache Beam / Dataflow transforms"]
  C --> D
  D --> E["Raw layer"]
  E --> F["Cleaned layer"]
  F --> G["Curated layer"]
  G --> H["BigQuery analytics tables"]
  G --> I["Cloud SQL / PostgreSQL serving schema"]
  D --> J["Dead-letter quarantine"]
  D --> K["Metrics, logs, pipeline health"]
  D --> L["Lineage audit records"]
```

### Local Architecture

Local mode uses Python runners and Docker Compose to mimic production concepts:

- Synthetic clickstream events are generated into `data/raw`.
- Batch and streaming runners apply Beam-style transforms in Python.
- Valid events move to `data/cleaned`, `data/curated`, and `data/analytics`.
- Invalid events are written to dead-letter JSONL files.
- PostgreSQL is available through Docker Compose for schema and serving-table simulation.
- Metrics and lineage files are emitted under `data/analytics`.

### GCP Production Architecture

Production mode maps the same logical flow onto Google Cloud:

- Pub/Sub topic and subscription ingest streaming events.
- Cloud Storage stores raw, cleaned, curated, analytics, temp, and dead-letter assets.
- Apache Beam pipelines run on Google Cloud Dataflow.
- BigQuery stores partitioned and clustered analytics tables.
- Cloud SQL/PostgreSQL supports operational serving and relational access patterns.
- Terraform provisions storage, messaging, warehouse, database, IAM, and Dataflow permissions.

## Pipeline Workflow

1. Generate realistic ecommerce events with timestamps, sessions, users, products, countries, devices, quantities, and order values.
2. Ingest events through local files or Pub/Sub.
3. Clean fields, normalize types, and standardize dimensions.
4. Validate required fields, schema rules, timestamps, duplicates, and anomalies.
5. Quarantine invalid records with explicit rejection reasons.
6. Enrich records with event date, hour, revenue flags, and traffic segments.
7. Map events into curated analytics schemas.
8. Aggregate hourly metrics using windowing-style logic.
9. Emit lineage and monitoring artifacts.

## Tech Stack

- Python
- Apache Beam with Google Cloud DataflowRunner support
- Google Pub/Sub
- BigQuery
- Cloud SQL/PostgreSQL
- Google Cloud Storage
- Docker and Docker Compose
- SQL
- Pytest
- Pandas-ready local analytics path
- Custom data quality framework
- Terraform
- GitHub Actions CI/CD

## Schema Design

The data model follows a layered architecture:

- `raw.clickstream_events`: immutable payload landing table.
- `cleaned.clickstream_events`: typed and validated events.
- `curated.fact_clickstream_events`: dimensional event facts.
- `analytics.hourly_event_metrics`: aggregate table for reporting.
- `audit.dead_letter_events`: quarantined invalid records.

BigQuery schemas use partitioning by event date and clustering by country, device type, and event type to keep analytics scalable and cost-aware.

## Data Quality Framework

Implemented checks include:

- Required-field null checks.
- Duplicate event detection.
- Event type schema validation.
- Timestamp parsing, stale-event checks, and future-event checks.
- Purchase-value anomaly detection.
- Dead-letter output with rejection reasons.

## Data Lineage

Lineage is tracked from:

`source -> Pub/Sub/GCS -> Dataflow/Beam -> raw -> cleaned -> curated -> BigQuery/PostgreSQL analytics`

Local mode writes lineage audit records to `data/analytics/lineage.jsonl`. In production, the same events can be exported to BigQuery, Cloud Logging, or a cataloging system.

## Monitoring & Observability

The project emits operational metrics for:

- Processed records.
- Failed records.
- Rejected records.
- Pipeline latency.
- Job health.
- Ingestion statistics.
- Dead-letter volume.

Production deployments should connect Dataflow, Pub/Sub, BigQuery, Cloud SQL, and Cloud Storage metrics to Cloud Monitoring dashboards and alerts.

## Security Considerations

- No hardcoded secrets.
- `.env.example` only.
- Service account authentication examples through environment variables.
- Terraform-managed IAM with a dedicated Dataflow service account.
- Cloud SQL template disables public IPv4.
- Credential files and Terraform state are ignored by git.
- Role-based access is simulated locally and documented for cloud deployment.

## Terraform Infrastructure Overview

Terraform provisions:

- GCS data lake bucket.
- Pub/Sub topic.
- Pub/Sub subscription.
- Pub/Sub dead-letter topic.
- BigQuery dataset.
- BigQuery fact and aggregate tables.
- Cloud SQL PostgreSQL instance, database, and user.
- Dataflow service account.
- IAM roles for Dataflow, Pub/Sub, BigQuery, Storage, and Cloud SQL.

## How to Run Locally

```bash
make setup
make run-batch
make run-streaming
make test
```

Run with Docker:

```bash
make docker-up
make docker-down
```

Expected local outputs:

- `data/raw/events.jsonl`
- `data/cleaned/events_cleaned.jsonl`
- `data/curated/events_curated.jsonl`
- `data/analytics/hourly_event_metrics.jsonl`
- `data/analytics/batch_metrics.json`
- `data/analytics/streaming_metrics.json`
- `data/analytics/lineage.jsonl`

## How to Deploy to Google Cloud

1. Configure `GCP_PROJECT_ID`, `GCP_REGION`, `GCP_GCS_BUCKET`, and service account credentials.
2. Review `configs/gcp_config.yaml`.
3. Provision infrastructure:

```bash
make terraform-init
make terraform-plan
make terraform-apply
```

4. Submit the Beam pipeline with `DataflowRunner` using the example in `docs/GCP_DEPLOYMENT.md`.
5. Create BigQuery tables from `sql/bigquery_schemas.sql` if you are not using Terraform-managed schemas.

## Docker Setup

Docker Compose starts PostgreSQL and a local pipeline runner:

```bash
docker compose up --build
```

The PostgreSQL container loads `sql/create_tables.sql` at startup so local relational schemas match the cloud-ready data model.

## Example Outputs

Example analytics row:

```json
{
  "event_date": "2026-05-06",
  "event_hour": 10,
  "country": "US",
  "device_type": "mobile",
  "event_type": "purchase",
  "events": 128,
  "revenue": 18425.72,
  "unique_users": 121
}
```

Example metrics:

```json
{
  "pipeline_name": "local_batch_pipeline",
  "processed_records": 4950,
  "rejected_records": 50,
  "latency_seconds": 2.31,
  "health": "healthy"
}
```

## Screenshots

Placeholders for recruiter-facing visuals:

- `docs/images/local-run-output.png`: terminal output after `make run-batch`.
- `docs/images/dataflow-job.png`: Dataflow job graph.
- `docs/images/bigquery-preview.png`: BigQuery analytics table preview.
- `docs/images/monitoring-dashboard.png`: Cloud Monitoring dashboard.

## Future Improvements

- Add dbt models for semantic marts.
- Add Airflow or Cloud Composer orchestration.
- Publish Dataflow templates for repeatable job launches.
- Add Great Expectations checkpoints alongside the custom quality framework.
- Add Looker Studio dashboard templates.
- Add load testing with configurable event rates.

## Resume-Ready Impact Bullets

- Designed and developed scalable batch and streaming data pipelines using Apache Beam, Google Cloud Dataflow, and Pub/Sub.
- Built a cloud-native data platform using BigQuery, Cloud SQL/PostgreSQL, Cloud Storage, and Terraform-based infrastructure.
- Processed millions of simulated events through distributed ingestion, validation, transformation, and analytics pipelines.
- Implemented domain-driven schema design, data quality validation, dead-letter handling, monitoring, and end-to-end lineage tracking.
- Containerized the platform using Docker and automated testing through GitHub Actions CI/CD.

## Repository Map

- `src/generators`: synthetic ecommerce event generation.
- `src/pipelines`: local batch, local streaming, and Dataflow-ready Beam pipeline entry points.
- `src/transforms`: cleaning, enrichment, and schema mapping.
- `src/quality`: validation and rejection logic.
- `src/lineage`: lineage audit event writer.
- `src/monitoring`: pipeline metrics exporter.
- `sql`: PostgreSQL and BigQuery schema plus analytics queries.
- `terraform`: GCP infrastructure as code.
- `docs`: architecture, deployment, security, monitoring, lineage, quality, and recruiter summary.

