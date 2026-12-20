"""Small pure-Python validation helper for road-length class summaries."""
import math


def class_length_shares(class_lengths, valid_total):
    """Return shares by class and unclassified share relative to valid_total.

    class_lengths maps class labels to mutually exclusive measured lengths.
    valid_total is the independently measured total in-scope valid road length.
    Units must match. This checks arithmetic only, not GIS geometry correctness.
    """
    if isinstance(valid_total, bool) or not isinstance(valid_total, (int, float)):
        raise TypeError("valid_total must be a numeric length")
    total = float(valid_total)
    if not math.isfinite(total) or total < 0:
        raise ValueError("valid_total must be finite and nonnegative")
    vals = {}
    for cls, value in class_lengths.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("class lengths must be numeric")
        x = float(value)
        if not math.isfinite(x) or x < 0:
            raise ValueError("class lengths must be finite and nonnegative")
        vals[cls] = x
    summed = sum(vals.values())
    tol = max(1e-9, total * 1e-9)
    if summed > total + tol:
        raise ValueError("class lengths exceed valid_total; check overlap or denominator")
    if total == 0:
        if summed > tol:
            raise ValueError("positive class length with zero denominator")
        return {"shares": {}, "unclassified_share": None, "valid_total": 0.0}
    return {
        "shares": {cls: value / total for cls, value in vals.items()},
        "unclassified_share": max(0.0, (total - summed) / total),
        "valid_total": total,
    }
