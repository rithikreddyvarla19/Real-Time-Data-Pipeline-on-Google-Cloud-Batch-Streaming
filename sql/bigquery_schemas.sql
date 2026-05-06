CREATE SCHEMA IF NOT EXISTS `PROJECT_ID.ecommerce_analytics`
OPTIONS(location = "US");

CREATE TABLE IF NOT EXISTS `PROJECT_ID.ecommerce_analytics.raw_clickstream_events` (
  event_id STRING,
  event_time TIMESTAMP,
  ingest_time TIMESTAMP,
  payload JSON,
  source_system STRING,
  loaded_at TIMESTAMP
)
PARTITION BY DATE(event_time)
CLUSTER BY source_system;

CREATE TABLE IF NOT EXISTS `PROJECT_ID.ecommerce_analytics.fact_clickstream_events` (
  event_id STRING NOT NULL,
  event_date DATE NOT NULL,
  event_hour INT64 NOT NULL,
  event_time TIMESTAMP NOT NULL,
  user_id STRING NOT NULL,
  session_id STRING NOT NULL,
  event_type STRING NOT NULL,
  product_id STRING NOT NULL,
  category STRING NOT NULL,
  device_type STRING NOT NULL,
  country STRING NOT NULL,
  revenue NUMERIC,
  traffic_segment STRING,
  processed_at TIMESTAMP
)
PARTITION BY event_date
CLUSTER BY country, device_type, event_type;

CREATE TABLE IF NOT EXISTS `PROJECT_ID.ecommerce_analytics.hourly_event_metrics` (
  event_date DATE NOT NULL,
  event_hour INT64 NOT NULL,
  country STRING NOT NULL,
  device_type STRING NOT NULL,
  event_type STRING NOT NULL,
  events INT64 NOT NULL,
  unique_users INT64 NOT NULL,
  revenue NUMERIC NOT NULL,
  updated_at TIMESTAMP
)
PARTITION BY event_date
CLUSTER BY country, device_type;

CREATE TABLE IF NOT EXISTS `PROJECT_ID.ecommerce_analytics.dead_letter_events` (
  dead_letter_id STRING NOT NULL,
  event_id STRING,
  payload JSON NOT NULL,
  errors ARRAY<STRING> NOT NULL,
  rejected_at TIMESTAMP NOT NULL
)
PARTITION BY DATE(rejected_at);

