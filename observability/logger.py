import json
import time
from datetime import datetime, UTC
from typing import Optional, Dict, Any


class EventLogger:
    """
    Minimal structured JSON logger writing to stdout.
    Use one instance per request or a shared instance with default fields.
    """

    def __init__(self, default_fields: Optional[Dict[str, Any]] = None):
        self.default_fields = default_fields or {}

    def log(self, level: str, event: str, **fields):
        payload = {
            "ts": datetime.now(UTC).isoformat(),
            "level": level,
            "event": event,
        }
        payload.update(self.default_fields)
        payload.update(fields)
        print(json.dumps(payload, ensure_ascii=False))

    def timed(self, event: str):
        """Context manager to time an event."""
        class _Timer:
            def __init__(self, outer):
                self.outer = outer
            def __enter__(self):
                self.start = time.perf_counter()
                return self
            def __exit__(self, exc_type, exc, tb):
                duration_ms = int((time.perf_counter() - self.start) * 1000)
                self.outer.log("info", event, duration_ms=duration_ms, error=str(exc) if exc else None)
        return _Timer(self)
