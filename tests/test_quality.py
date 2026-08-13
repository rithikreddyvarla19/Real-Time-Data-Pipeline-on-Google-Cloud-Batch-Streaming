from datetime import UTC, datetime

from src.quality.validators import validate_event


def _valid_event():
    return {
        "event_id": "event-1",
        "event_time": datetime.now(UTC).isoformat(),
        "user_id": "user-1",
        "session_id": "session-1",
        "event_type": "purchase",
        "product_id": "sku-1",
        "device_type": "mobile",
        "country": "US",
        "source_system": "unit-test",
        "order_value": 100,
    }


def test_validate_event_accepts_valid_payload():
    result = validate_event(_valid_event(), set())
    assert result.is_valid
    assert result.errors == []


def test_validate_event_rejects_missing_field():
    event = _valid_event()
    event["user_id"] = None
    result = validate_event(event, set())
    assert not result.is_valid
    assert any("missing_required_fields" in error for error in result.errors)


def test_validate_event_detects_duplicates():
    seen = set()
    assert validate_event(_valid_event(), seen).is_valid
    result = validate_event(_valid_event(), seen)
    assert not result.is_valid
    assert "duplicate_event_id" in result.errors


def test_validate_event_rejects_malformed_and_non_finite_order_values():
    for value in ("not-a-number", float("nan"), float("inf"), -1):
        event = _valid_event()
        event["order_value"] = value
        result = validate_event(event)
        assert "invalid_order_value" in result.errors
