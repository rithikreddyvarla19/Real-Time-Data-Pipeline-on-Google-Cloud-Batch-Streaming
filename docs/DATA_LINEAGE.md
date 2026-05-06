# Data Lineage

Lineage is tracked as append-only JSONL audit records in local mode and can be exported to Cloud Logging, BigQuery, or a catalog in production.

Path:

`source -> Pub/Sub/GCS -> Dataflow/Beam -> raw -> cleaned -> curated -> BigQuery/PostgreSQL analytics`

Each lineage record captures source, process, target, record count, status, and event time.

