from __future__ import annotations

import argparse
import json
import random
import uuid
from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from pathlib import Path

EVENT_TYPES = ["page_view", "search", "add_to_cart", "checkout", "purchase"]
DEVICE_TYPES = ["desktop", "mobile", "tablet"]
COUNTRIES = ["US", "CA", "GB", "DE", "IN", "AU"]


def generate_event(sequence: int, base_time: datetime | None = None) -> dict:
    """Create one realistic ecommerce clickstream event."""

    event_time = (base_time or datetime.now(UTC)) + timedelta(
        milliseconds=sequence * random.randint(5, 80)
    )
    event_type = random.choices(EVENT_TYPES, weights=[55, 20, 12, 8, 5], k=1)[0]
    order_value = round(random.uniform(12, 700), 2) if event_type == "purchase" else 0.0
    return {
        "event_id": str(uuid.uuid4()),
        "event_time": event_time.isoformat(),
        "ingest_time": datetime.now(UTC).isoformat(),
        "user_id": f"user_{random.randint(1, 20000):06d}",
        "session_id": f"session_{random.randint(1, 80000):08d}",
        "event_type": event_type,
        "product_id": f"sku_{random.randint(1, 5000):05d}",
        "category": random.choice(
            ["electronics", "home", "fashion", "sports", "beauty"]
        ),
        "device_type": random.choice(DEVICE_TYPES),
        "country": random.choice(COUNTRIES),
        "order_value": order_value,
        "quantity": random.randint(1, 5)
        if event_type in {"add_to_cart", "purchase"}
        else 0,
        "source_system": "synthetic_ecommerce_stream",
    }


def generate_events(count: int, invalid_rate: float = 0.01) -> Iterable[dict]:
    """Yield synthetic events with a small controlled invalid-event rate."""

    base_time = datetime.now(UTC) - timedelta(minutes=10)
    for sequence in range(count):
        event = generate_event(sequence, base_time)
        if random.random() < invalid_rate:
            event[random.choice(["event_id", "event_time", "user_id"])] = None
        yield event


def write_jsonl(path: str | Path, count: int) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        for event in generate_events(count):
            handle.write(json.dumps(event) + "\n")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/raw/events.jsonl")
    parser.add_argument("--events", type=int, default=1000)
    args = parser.parse_args()
    print(write_jsonl(args.output, args.events))


if __name__ == "__main__":
    main()
