resource "google_pubsub_topic" "events" {
  name   = "${local.name_prefix}-ecommerce-events"
  labels = local.labels
}

resource "google_pubsub_subscription" "dataflow" {
  name                       = "${local.name_prefix}-ecommerce-events-dataflow"
  topic                      = google_pubsub_topic.events.name
  ack_deadline_seconds       = 60
  message_retention_duration = "604800s"
  labels                     = local.labels

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.dead_letter.id
    max_delivery_attempts = 5
  }
}

resource "google_pubsub_topic" "dead_letter" {
  name   = "${local.name_prefix}-dead-letter-events"
  labels = local.labels
}

