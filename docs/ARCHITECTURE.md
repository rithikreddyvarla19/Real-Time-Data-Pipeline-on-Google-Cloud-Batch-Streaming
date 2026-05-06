# Architecture

This project models a production data platform with two execution modes.

Local mode uses Docker Compose, PostgreSQL, JSONL files, and Python pipeline runners to simulate Pub/Sub, Dataflow, Cloud Storage, BigQuery, and Cloud SQL concepts on a laptop.

GCP production mode maps the same logical pipeline to Pub/Sub, Apache Beam on DataflowRunner, Cloud Storage landing zones, BigQuery analytics tables, and Cloud SQL/PostgreSQL serving schemas.

```mermaid
flowchart LR
  A[Synthetic ecommerce events] --> B[Pub/Sub or local queue]
  A --> C[GCS or local raw files]
  B --> D[Apache Beam transforms]
  C --> D
  D --> E[Raw layer]
  E --> F[Cleaned layer]
  F --> G[Curated layer]
  G --> H[BigQuery analytics]
  G --> I[Cloud SQL/PostgreSQL]
  D --> J[Dead-letter quarantine]
  D --> K[Metrics and logs]
  D --> L[Lineage events]
```

