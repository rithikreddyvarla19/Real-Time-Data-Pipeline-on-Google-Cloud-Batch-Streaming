from __future__ import annotations

"""Apache Beam pipeline skeleton for DirectRunner and DataflowRunner deployments."""

import argparse
import json

try:
    import apache_beam as beam
    from apache_beam.options.pipeline_options import PipelineOptions
except ImportError:  # Keeps local unit tests lightweight when Beam is not installed.
    beam = None
    PipelineOptions = object

from src.quality.validators import validate_event
from src.transforms.event_transforms import (
    clean_event,
    enrich_event,
    map_to_analytics_row,
)


class ParseJson(beam.DoFn if beam else object):
    def process(self, element):
        yield json.loads(
            element.decode("utf-8") if isinstance(element, bytes) else element
        )


class ValidateAndMap(beam.DoFn if beam else object):
    def process(self, event):
        cleaned = clean_event(event)
        result = validate_event(cleaned)
        if result.is_valid:
            yield beam.pvalue.TaggedOutput(
                "valid", map_to_analytics_row(enrich_event(cleaned))
            )
        else:
            yield beam.pvalue.TaggedOutput(
                "invalid", {"event": event, "errors": result.errors}
            )


def build_pipeline(argv: list[str] | None = None) -> None:
    if beam is None:
        raise RuntimeError("apache-beam is required to run the Dataflow pipeline")

    parser = argparse.ArgumentParser()
    parser.add_argument("--input_subscription", required=True)
    parser.add_argument("--valid_output", required=True)
    parser.add_argument("--dead_letter_output", required=True)
    known_args, pipeline_args = parser.parse_known_args(argv)

    options = PipelineOptions(pipeline_args, streaming=True, save_main_session=True)
    with beam.Pipeline(options=options) as pipeline:
        parsed = (
            pipeline
            | "Read PubSub"
            >> beam.io.ReadFromPubSub(subscription=known_args.input_subscription)
            | "Parse JSON" >> beam.ParDo(ParseJson())
            | "Validate Clean Enrich Map"
            >> beam.ParDo(ValidateAndMap()).with_outputs("valid", "invalid")
        )
        parsed.valid | "Write Valid Rows" >> beam.io.WriteToText(
            known_args.valid_output
        )
        parsed.invalid | "Write Dead Letters" >> beam.io.WriteToText(
            known_args.dead_letter_output
        )


if __name__ == "__main__":
    build_pipeline()
