from datetime import UTC, datetime

from src.transforms.event_transforms import (
    clean_event,
    enrich_event,
    map_to_analytics_row,
)


def test_clean_enrich_and_map_event():
    event = {
        "event_id": "1",
        "event_time": datetime.now(UTC).isoformat(),
        "event_type": " PURCHASE ",
        "country": "us",
        "device_type": "Mobile",
        "order_value": "42.50",
        "quantity": "2",
        "user_id": "user-1",
    }
    cleaned = clean_event(event)
    enriched = enrich_event(cleaned)
    row = map_to_analytics_row(enriched)
    assert cleaned["event_type"] == "purchase"
    assert enriched["revenue"] == 42.5
    assert row["events"] == 1
    assert row["unique_user_key"] == "user-1"
