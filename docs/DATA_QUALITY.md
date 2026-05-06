# Data Quality

The validation framework covers:

- Null checks for required fields.
- Duplicate event detection by `event_id`.
- Schema and domain checks for event type.
- Timestamp validation for malformed, stale, and future events.
- Purchase anomaly detection using configurable thresholds.
- Dead-letter outputs for rejected records.

These checks are implemented in `src/quality/validators.py` and exercised through pytest.

