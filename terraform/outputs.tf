output "pubsub_topic" {
  value = google_pubsub_topic.events.id
}

output "pubsub_subscription" {
  value = google_pubsub_subscription.dataflow.id
}

output "data_lake_bucket" {
  value = google_storage_bucket.data_lake.url
}

output "bigquery_dataset" {
  value = google_bigquery_dataset.analytics.dataset_id
}

output "cloudsql_instance" {
  value = google_sql_database_instance.postgres.connection_name
}

output "dataflow_service_account" {
  value = google_service_account.dataflow.email
}

