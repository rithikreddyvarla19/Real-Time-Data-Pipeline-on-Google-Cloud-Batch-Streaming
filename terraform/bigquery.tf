resource "google_bigquery_dataset" "analytics" {
  dataset_id                 = "ecommerce_analytics_${var.environment}"
  location                   = "US"
  delete_contents_on_destroy = false
  labels                     = local.labels
}

resource "google_bigquery_table" "fact_clickstream_events" {
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "fact_clickstream_events"

  time_partitioning {
    type  = "DAY"
    field = "event_date"
  }

  clustering = ["country", "device_type", "event_type"]
  schema = jsonencode([
    { name = "event_id", type = "STRING", mode = "REQUIRED" },
    { name = "event_date", type = "DATE", mode = "REQUIRED" },
    { name = "event_hour", type = "INTEGER", mode = "REQUIRED" },
    { name = "event_time", type = "TIMESTAMP", mode = "REQUIRED" },
    { name = "user_id", type = "STRING", mode = "REQUIRED" },
    { name = "session_id", type = "STRING", mode = "REQUIRED" },
    { name = "event_type", type = "STRING", mode = "REQUIRED" },
    { name = "product_id", type = "STRING", mode = "REQUIRED" },
    { name = "category", type = "STRING", mode = "REQUIRED" },
    { name = "device_type", type = "STRING", mode = "REQUIRED" },
    { name = "country", type = "STRING", mode = "REQUIRED" },
    { name = "revenue", type = "NUMERIC", mode = "NULLABLE" },
    { name = "traffic_segment", type = "STRING", mode = "NULLABLE" },
    { name = "processed_at", type = "TIMESTAMP", mode = "NULLABLE" }
  ])
}

resource "google_bigquery_table" "hourly_event_metrics" {
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "hourly_event_metrics"

  time_partitioning {
    type  = "DAY"
    field = "event_date"
  }

  clustering = ["country", "device_type"]
  schema = jsonencode([
    { name = "event_date", type = "DATE", mode = "REQUIRED" },
    { name = "event_hour", type = "INTEGER", mode = "REQUIRED" },
    { name = "country", type = "STRING", mode = "REQUIRED" },
    { name = "device_type", type = "STRING", mode = "REQUIRED" },
    { name = "event_type", type = "STRING", mode = "REQUIRED" },
    { name = "events", type = "INTEGER", mode = "REQUIRED" },
    { name = "unique_users", type = "INTEGER", mode = "REQUIRED" },
    { name = "revenue", type = "NUMERIC", mode = "REQUIRED" },
    { name = "updated_at", type = "TIMESTAMP", mode = "NULLABLE" }
  ])
}

