"""Small, GIS-agnostic helpers for explicit min-max scoring and strict WLC.

These functions do not align spatial data or choose policy parameters.
"""
from math import isfinite
from typing import Mapping, Sequence, Optional


def scale_minmax(values: Sequence[Optional[float]], low: float, high: float,
                 direction: str = "benefit", clip: bool = False):
    """Scale values to [0, 1] using explicit bounds and preference direction.

    None and NaN remain None. Values outside bounds raise unless clip=True.
    Constant bounds and infinities are errors.
    """
    if not isfinite(low) or not isfinite(high) or low >= high:
        raise ValueError("low and high must be finite and low < high")
    if direction not in ("benefit", "cost"):
        raise ValueError("direction must be 'benefit' or 'cost'")
    out = []
    for value in values:
        if value is None:
            out.append(None)
            continue
        if isinstance(value, bool):
            raise TypeError("boolean is not a numeric indicator")
        v = float(value)
        if v != v:  # NaN is missing
            out.append(None)
            continue
        if not isfinite(v):
            raise ValueError("indicator values must be finite or missing")
        if (v < low or v > high) and not clip:
            raise ValueError("indicator value outside explicit bounds")
        v = min(high, max(low, v)) if clip else v
        z = (v - low) / (high - low)
        out.append(z if direction == "benefit" else 1.0 - z)
    return out


def weighted_composite(criteria: Mapping[str, Sequence[Optional[float]]],
                       weights: Mapping[str, float], eligible=None):
    """Return complete-case WLC scores; ineligible or missing alternatives are None.

    Weight magnitudes are normalized to sum to one. Keys must match exactly.
    """
    if not criteria:
        raise ValueError("at least one criterion is required")
    if set(criteria) != set(weights):
        raise ValueError("criterion and weight keys must match exactly")
    n = len(next(iter(criteria.values())))
    if any(len(v) != n for v in criteria.values()):
        raise ValueError("all criteria must have the same length")
    if eligible is None:
        eligible = [True] * n
    if len(eligible) != n:
        raise ValueError("eligible must have one value per alternative")
    ws = {}
    for k, w in weights.items():
        if isinstance(w, bool) or not isfinite(float(w)) or float(w) < 0:
            raise ValueError("weights must be finite nonnegative numbers")
        ws[k] = float(w)
    total = sum(ws.values())
    if total <= 0:
        raise ValueError("at least one weight must be positive")
    ws = {k: w / total for k, w in ws.items()}
    result = []
    for i in range(n):
        if not eligible[i]:
            result.append(None)
            continue
        vals = {}
        missing = False
        for k, col in criteria.items():
            v = col[i]
            if v is None:
                missing = True
                break
            if isinstance(v, bool):
                raise TypeError("boolean criterion score is invalid")
            v = float(v)
            if v != v:
                missing = True
                break
            if not isfinite(v):
                raise ValueError("criterion scores must be finite or missing")
            vals[k] = v
        result.append(None if missing else sum(ws[k] * vals[k] for k in criteria))
    return result
