"""Small defensive pandas helpers for geographic identifier joins."""
from __future__ import annotations

from typing import Sequence


def merge_checked(left, right, *, on: str | Sequence[str], how: str = "left",
                  validate: str = "many_to_one", indicator: str = "_merge"):
    """Merge frames after rejecting null keys; pandas otherwise matches nulls.

    Cardinality is delegated to pandas ``validate``. Returns pandas merge
    output with an indicator column. Does not establish that key semantics
    or geographic vintages are equivalent; callers must establish that.
    """
    import pandas as pd

    keys = [on] if isinstance(on, str) else list(on)
    if not keys:
        raise ValueError("at least one key column is required")
    for label, frame in (("left", left), ("right", right)):
        absent = [key for key in keys if key not in frame.columns]
        if absent:
            raise KeyError(f"{label} missing key columns: {absent}")
        if frame[keys].isna().any().any():
            raise ValueError(f"{label} contains null join keys; handle them explicitly")
    if indicator in left.columns or indicator in right.columns:
        raise ValueError(f"indicator column {indicator!r} already exists")
    return left.merge(right, on=keys, how=how, validate=validate,
                      indicator=indicator)


def audit_merge(left, right, *, on, how="left", validate="many_to_one"):
    """Return a compact, JSON-friendly join audit or the validation error type."""
    import pandas as pd
    if isinstance(left, dict):
        left = pd.DataFrame(left)
    if isinstance(right, dict):
        right = pd.DataFrame(right)
    try:
        joined = merge_checked(left, right, on=on, how=how, validate=validate)
    except Exception as exc:
        # This report function surfaces failure categories; merge_checked itself raises.
        return {"error": type(exc).__name__}
    keys = [on] if isinstance(on, str) else list(on)
    return {
        "rows": len(joined),
        "indicators": joined["_merge"].astype(str).tolist(),
        "ids": joined[keys].values.tolist() if len(keys) > 1 else joined[keys[0]].tolist(),
    }
