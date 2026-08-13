from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from src.transforms.event_transforms import parse_timestamp

REQUIRED_FIELDS = {
    "event_id",
    "event_time",
    "user_id",
    "session_id",
    "event_type",
    "product_id",
    "device_type",
    "country",
    "source_system",
}
VALID_EVENT_TYPES = {"page_view", "search", "add_to_cart", "checkout", "purchase"}


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    errors: list[str]


def validate_event(
    event: dict, seen_event_ids: set[str] | None = None, anomaly_threshold: float = 5000
) -> ValidationResult:
    """Run schema, null, timestamp, duplicate, and anomaly checks."""

    errors: list[str] = []
    missing = sorted(
        field for field in REQUIRED_FIELDS if event.get(field) in (None, "")
    )
    if missing:
        errors.append(f"missing_required_fields:{','.join(missing)}")

    if event.get("event_type") not in VALID_EVENT_TYPES:
        errors.append("invalid_event_type")

    event_time = parse_timestamp(event.get("event_time"))
    if not event_time:
        errors.append("invalid_event_time")
    else:
        now = datetime.now(UTC)
        if event_time > now + timedelta(minutes=5):
            errors.append("future_event_time")
        if event_time < now - timedelta(days=30):
            errors.append("stale_event_time")

    event_id = event.get("event_id")
    if seen_event_ids is not None and event_id in seen_event_ids:
        errors.append("duplicate_event_id")
    if seen_event_ids is not None and event_id:
        seen_event_ids.add(event_id)

    try:
        order_value = float(event.get("order_value") or 0)
        if not math.isfinite(order_value) or order_value < 0:
            errors.append("invalid_order_value")
        elif order_value > anomaly_threshold:
            errors.append("order_value_anomaly")
    except (TypeError, ValueError):
        errors.append("invalid_order_value")

    return ValidationResult(is_valid=not errors, errors=errors)
