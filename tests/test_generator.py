from src.generators.event_generator import generate_event, generate_events


def test_generate_event_has_required_fields():
    event = generate_event(1)
    assert event["event_id"]
    assert event["event_time"]
    assert event["user_id"].startswith("user_")
    assert event["source_system"] == "synthetic_ecommerce_stream"


def test_generate_events_count():
    assert len(list(generate_events(25, invalid_rate=0))) == 25

