"""
Prompt Loader utility for Tattvya AI.

Decouples prompt engineering from Python source code by reading versioned
Markdown prompt templates from the prompts/ directory.
"""

from pathlib import Path
from typing import Dict, Any, Optional

PROMPTS_DIR = Path(__file__).resolve().parents[1] / "prompts"
_TEMPLATE_CACHE: Dict[str, str] = {}


def load_prompt(name: str, **kwargs) -> str:
    """
    Load a prompt template from prompts/<name>.md and substitute kwargs.
    
    Example:
        prompt = load_prompt("judge_synthesis", query="Is Earth flat?", detective_report="...")
    """
    clean_name = name[:-3] if name.endswith(".md") else name
    
    if clean_name in _TEMPLATE_CACHE:
        template = _TEMPLATE_CACHE[clean_name]
    else:
        target_path = PROMPTS_DIR / f"{clean_name}.md"
        if not target_path.exists():
            raise FileNotFoundError(f"Prompt template not found: {target_path}")
        template = target_path.read_text(encoding="utf-8")
        _TEMPLATE_CACHE[clean_name] = template

    if not kwargs:
        return template

    try:
        return template.format(**kwargs)
    except KeyError as e:
        # If any placeholder was not supplied, do a best-effort safe format
        import string
        class SafeDict(dict):
            def __missing__(self, key):
                return f"{{{key}}}"
        return string.Formatter().vformat(template, (), SafeDict(kwargs))


def reload_prompts():
    """Clear in-memory cache to force reloading from disk."""
    _TEMPLATE_CACHE.clear()
