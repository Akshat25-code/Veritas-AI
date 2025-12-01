import json
from pathlib import Path
from jsonschema import validate


def validate_verdict(verdict: dict) -> None:
    """Validate a verdict dict against the JSON schema. Raises on error."""
    schema_path = Path(__file__).resolve().parents[1] / "schemas" / "verdict_schema.json"
    with open(schema_path, "r", encoding="utf-8") as f:
        schema = json.load(f)
    validate(instance=verdict, schema=schema)
