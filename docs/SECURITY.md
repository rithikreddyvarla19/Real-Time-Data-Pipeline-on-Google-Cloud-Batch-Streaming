# Security

Security practices included in this project:

- `.env.example` documents configuration without storing secrets.
- Service account authentication is passed through environment variables.
- Terraform creates a dedicated Dataflow service account.
- IAM permissions are scoped to Dataflow, Pub/Sub subscriber, BigQuery data editor, Storage object admin, and Cloud SQL client needs.
- Cloud SQL disables public IPv4 in the template.
- Generated credentials and state files are ignored by git.

