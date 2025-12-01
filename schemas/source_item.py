from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
from urllib.parse import urlparse
import uuid


@dataclass
class SourceItem:
    """
    Normalized representation of a discovered source.

    Contract:
    - id: unique id for correlation
    - title: human-readable title
    - url: canonical URL
    - snippet: short text from search engine
    - content: cleaned extracted page text (truncated)
    - domain: parsed domain from url
    - status: one of {"success", "failed", "fallback"}
    - fetched_at: ISO8601 timestamp
    - tier_hint: optional preliminary quality tier (S/A/B/C/F)
    """

    title: str
    url: str
    snippet: str = ""
    content: str = ""
    status: str = "success"
    fetched_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    domain: str = ""
    tier_hint: Optional[str] = None

    def __post_init__(self):
        try:
            parsed = urlparse(self.url)
            self.domain = parsed.netloc
        except Exception:
            self.domain = ""
