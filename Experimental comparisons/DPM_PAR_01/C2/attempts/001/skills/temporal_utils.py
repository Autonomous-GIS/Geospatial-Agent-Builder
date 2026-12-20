"""Small stdlib helper for offset-aware ISO-8601 instants only.

This intentionally does not guess a timezone for naive local time or treat
calendar dates as instants. Resolve those using source-specific metadata.
"""
from datetime import datetime, timezone


def parse_offset_iso8601(value):
    """Return auditable UTC parse status for an offset-aware ISO-8601 string.

    Returns a JSON-friendly dict with status in {missing, invalid,
    timezone_missing, ok}; `utc` is canonical UTC ISO text only when ok.
    This is not a general-purpose parser for arbitrary provider date formats.
    """
    if value is None or value == "":
        return {"status": "missing", "utc": None}
    if not isinstance(value, str):
        return {"status": "invalid", "utc": None}
    try:
        text=value.strip()
        if not text:
            return {"status": "missing", "utc": None}
        if text.endswith(("Z", "z")):
            text=text[:-1] + "+00:00"
        parsed=datetime.fromisoformat(text)
    except (ValueError, OverflowError):
        return {"status": "invalid", "utc": None}
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return {"status": "timezone_missing", "utc": None}
    normalized=parsed.astimezone(timezone.utc)
    return {"status": "ok", "utc": normalized.isoformat().replace("+00:00", "Z")}
