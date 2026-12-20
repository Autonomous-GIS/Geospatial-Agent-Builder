"""Small dependency-free preflight checks for attribute/weights alignment."""
from __future__ import annotations
import math
from typing import Sequence, Any


def audit_inputs(ids: Sequence[Any], values: Sequence[float], weights_ids: Sequence[Any] | None = None) -> dict:
    """Return preflight issues; does not validate geometries or statistical assumptions."""
    issues = []
    if len(ids) != len(values):
        issues.append("id_value_length_mismatch")
    try:
        if len(set(ids)) != len(ids):
            issues.append("duplicate_ids")
    except TypeError:
        issues.append("unhashable_ids")
    numeric = []
    for value in values:
        try:
            x = float(value)
        except (TypeError, ValueError, OverflowError):
            numeric.append(None)
            continue
        numeric.append(x if math.isfinite(x) else None)
    if any(x is None for x in numeric):
        issues.append("nonfinite_or_nonnumeric_values")
    finite = [x for x in numeric if x is not None]
    if len(finite) == len(values) and finite and all(x == finite[0] for x in finite):
        issues.append("zero_variance")
    if weights_ids is not None:
        if len(weights_ids) != len(ids):
            issues.append("weights_length_mismatch")
        elif list(weights_ids) != list(ids):
            issues.append("weights_id_order_mismatch")
    return {"ok": not issues, "n": len(ids), "issues": issues}
