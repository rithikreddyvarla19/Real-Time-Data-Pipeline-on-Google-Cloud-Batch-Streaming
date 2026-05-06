CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS cleaned;
CREATE SCHEMA IF NOT EXISTS curated;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS audit;

CREATE TABLE IF NOT EXISTS raw.clickstream_events (
    event_id TEXT,
    event_time TIMESTAMPTZ,
    ingest_time TIMESTAMPTZ,
    payload JSONB NOT NULL,
    source_system TEXT NOT NULL,
    loaded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cleaned.clickstream_events (
    event_id TEXT PRIMARY KEY,
    event_time TIMESTAMPTZ NOT NULL,
    ingest_time TIMESTAMPTZ NOT NULL,
    user_id TEXT NOT NULL,
    session_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    product_id TEXT NOT NULL,
    category TEXT NOT NULL,
    device_type TEXT NOT NULL,
    country TEXT NOT NULL,
    order_value NUMERIC(12,2) DEFAULT 0,
    quantity INTEGER DEFAULT 0,
    processed_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS curated.fact_clickstream_events (
    event_id TEXT PRIMARY KEY,
    event_date DATE NOT NULL,
    event_hour INTEGER NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    user_id TEXT NOT NULL,
    session_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    product_id TEXT NOT NULL,
    category TEXT NOT NULL,
    device_type TEXT NOT NULL,
    country TEXT NOT NULL,
    revenue NUMERIC(12,2) DEFAULT 0,
    traffic_segment TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analytics.hourly_event_metrics (
    event_date DATE NOT NULL,
    event_hour INTEGER NOT NULL,
    country TEXT NOT NULL,
    device_type TEXT NOT NULL,
    event_type TEXT NOT NULL,
    events BIGINT NOT NULL,
    unique_users BIGINT NOT NULL,
    revenue NUMERIC(14,2) NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (event_date, event_hour, country, device_type, event_type)
);

CREATE TABLE IF NOT EXISTS audit.dead_letter_events (
    dead_letter_id BIGSERIAL PRIMARY KEY,
    event_id TEXT,
    payload JSONB NOT NULL,
    errors TEXT[] NOT NULL,
    rejected_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_cleaned_event_time ON cleaned.clickstream_events(event_time);
CREATE INDEX IF NOT EXISTS idx_curated_event_date ON curated.fact_clickstream_events(event_date);
CREATE INDEX IF NOT EXISTS idx_curated_country_device ON curated.fact_clickstream_events(country, device_type);

