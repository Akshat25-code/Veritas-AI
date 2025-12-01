import os
import time
from contextlib import contextmanager
from observability.logger import EventLogger

_ENABLE = os.getenv("ENABLE_TRACING") in {"1", "true", "True"}

logger = EventLogger({"subsystem": "tracing"})

@contextmanager
def span(name: str, **attrs):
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
