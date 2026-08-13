from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path


def read_jsonl(path: str | Path) -> list[dict]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write_jsonl(path: str | Path, rows: Iterable[dict]) -> int:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output_path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, default=str) + "\n")
            count += 1
    return count


def aggregate_analytics(rows: Iterable[dict]) -> list[dict]:
    grouped: dict[tuple, dict] = {}
    users: defaultdict[tuple, set] = defaultdict(set)
    for row in rows:
        key = (
            row["event_date"],
            row["event_hour"],
            row["country"],
            row["device_type"],
            row["event_type"],
        )
        grouped.setdefault(
            key,
            {
                "event_date": row["event_date"],
                "event_hour": row["event_hour"],
                "country": row["country"],
                "device_type": row["device_type"],
                "event_type": row["event_type"],
                "events": 0,
                "revenue": 0.0,
                "unique_users": 0,
            },
        )
        grouped[key]["events"] += row["events"]
        grouped[key]["revenue"] += row["revenue"]
        users[key].add(row["unique_user_key"])
    for key, value in grouped.items():
        value["unique_users"] = len(users[key])
        value["revenue"] = round(value["revenue"], 2)
    return sorted(
        grouped.values(),
        key=lambda item: (item["event_date"], item["event_hour"], item["country"]),
    )
