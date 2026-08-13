from __future__ import annotations

from datetime import UTC, datetime


def parse_timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)
    except ValueError:
        return None


def clean_event(event: dict) -> dict:
    """Normalize field types and add processing metadata."""

    cleaned = dict(event)
    cleaned["event_type"] = str(cleaned.get("event_type", "")).lower().strip()
    cleaned["country"] = str(cleaned.get("country", "")).upper().strip()
    cleaned["device_type"] = str(cleaned.get("device_type", "")).lower().strip()
    cleaned["order_value"] = float(cleaned.get("order_value") or 0)
    cleaned["quantity"] = int(cleaned.get("quantity") or 0)
    cleaned["processed_at"] = datetime.now(UTC).isoformat()
    return cleaned


def enrich_event(event: dict) -> dict:
    """Add derived dimensions used by analytics tables."""

    event_time = parse_timestamp(event.get("event_time"))
    enriched = dict(event)
    enriched["event_date"] = event_time.date().isoformat() if event_time else None
    enriched["event_hour"] = event_time.hour if event_time else None
    enriched["is_revenue_event"] = enriched["event_type"] == "purchase"
    enriched["revenue"] = (
        enriched["order_value"] if enriched["is_revenue_event"] else 0.0
    )
    enriched["traffic_segment"] = (
        "international" if enriched.get("country") != "US" else "domestic"
    )
    return enriched


def map_to_analytics_row(event: dict) -> dict:
    return {
        "event_date": event["event_date"],
        "event_hour": event["event_hour"],
        "country": event["country"],
        "device_type": event["device_type"],
        "event_type": event["event_type"],
        "events": 1,
        "revenue": event["revenue"],
        "unique_user_key": event["user_id"],
    }
