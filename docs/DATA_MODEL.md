# Data Model

The model follows a layered warehouse pattern:

- `raw.clickstream_events`: immutable event payloads with source metadata.
- `cleaned.clickstream_events`: typed, deduplicated, quality-approved events.
- `curated.fact_clickstream_events`: analytics-ready event facts with derived dimensions.
- `analytics.hourly_event_metrics`: aggregated reporting table partitioned by event date.
- `audit.dead_letter_events`: rejected records with validation errors.

BigQuery tables are partitioned by `event_date` or rejection date and clustered by common query filters such as country, device type, and event type.

