import os
import time
from contextlib import contextmanager
from observability.logger import EventLogger

_ENABLE = os.getenv("ENABLE_TRACING") in {"1", "true", "True"}
_OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")

logger = EventLogger({"subsystem": "tracing"})

_OTEL_TRACER = None
if _OTLP_ENDPOINT:
    try:
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        trace.set_tracer_provider(TracerProvider())
        _OTEL_TRACER = trace.get_tracer("tattvya_ai")
        _OTEL_EXPORTER = OTLPSpanExporter(endpoint=_OTLP_ENDPOINT)
        trace.get_tracer_provider().add_span_processor(BatchSpanProcessor(_OTEL_EXPORTER))
    except Exception as e:
        logger.log("warning", "otel.init_failed", error=str(e))
        _OTEL_TRACER = None

@contextmanager
def span(name: str, **attrs):
    # OTLP path when configured; otherwise local log scaffold.
    if _OTEL_TRACER is not None:
        with _OTEL_TRACER.start_as_current_span(name) as otel_span:
            for k, v in attrs.items():
                try:
                    otel_span.set_attribute(k, str(v))
                except Exception:
                    pass
            start = time.time()
            try:
                yield
            except Exception as e:
                logger.log("error", "trace.error", span=name, error=str(e))
                raise
            finally:
                dur = round((time.time() - start) * 1000, 2)
                logger.log("info", "trace.end", span=name, duration_ms=dur, **attrs)
        return
    if not _ENABLE:
        yield
        return
    start = time.time()
    logger.log("info", "trace.start", span=name, **attrs)
    try:
        yield
    except Exception as e:
        logger.log("error", "trace.error", span=name, error=str(e))
        raise
    finally:
        dur = round((time.time() - start) * 1000, 2)
        logger.log("info", "trace.end", span=name, duration_ms=dur, **attrs)
