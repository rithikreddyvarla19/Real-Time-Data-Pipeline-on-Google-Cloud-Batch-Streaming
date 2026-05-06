# Monitoring

Local runs emit metrics JSON files with processed records, rejected records, failed records, latency, job health, and completion timestamps.

Production deployment should wire these signals to Cloud Monitoring:

- Dataflow job health and backlog.
- Pub/Sub oldest unacked message age.
- BigQuery load and query failures.
- Dead-letter event volume.
- Pipeline latency and throughput.
- Cloud SQL CPU, storage, and connections.

