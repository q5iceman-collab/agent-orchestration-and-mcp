"""Send OpenTelemetry spans to Jaeger (running in Docker) so one run shows every step."""
from opentelemetry import propagate, trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

ENDPOINT = "http://localhost:4318/v1/traces"
_provider = None


def setup(service):
    """Call once per process: 'newsroom' for the team, 'fact-checker' for the A2A server."""
    global _provider
    _provider = TracerProvider(resource=Resource.create({"service.name": service}))
    _provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=ENDPOINT)))
    trace.set_tracer_provider(_provider)


def tracer():
    return trace.get_tracer("newsroom")


def carrier():
    """The current trace context, to send along with an A2A request."""
    data = {}
    propagate.inject(data)
    return data


def resume(data):
    return propagate.extract(data or {})


def flush():
    if _provider:
        _provider.force_flush()
