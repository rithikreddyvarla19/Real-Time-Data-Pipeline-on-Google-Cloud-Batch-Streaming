# GCP Deployment

1. Create or select a Google Cloud project.
2. Enable Dataflow, Pub/Sub, BigQuery, Cloud SQL Admin, Cloud Storage, IAM, and Secret Manager APIs.
3. Create a Terraform variables file with `project_id`, `region`, `bucket_name`, and `db_password`.
4. Run `make terraform-init`, `make terraform-plan`, and `make terraform-apply`.
5. Build and submit the Beam pipeline with `DataflowRunner`, passing the Pub/Sub subscription, GCS staging/temp locations, region, project, and service account.

Example Dataflow command:

```bash
python -m src.pipelines.dataflow_pipeline \
  --runner DataflowRunner \
  --project "$GCP_PROJECT_ID" \
  --region "$GCP_REGION" \
  --temp_location "gs://$GCP_GCS_BUCKET/temp" \
  --staging_location "gs://$GCP_GCS_BUCKET/staging" \
  --service_account_email "$DATAFLOW_SERVICE_ACCOUNT" \
  --input_subscription "projects/$GCP_PROJECT_ID/subscriptions/ecommerce-events-dataflow" \
  --valid_output "gs://$GCP_GCS_BUCKET/curated/dataflow-valid" \
  --dead_letter_output "gs://$GCP_GCS_BUCKET/dead-letter/dataflow-invalid"
```

