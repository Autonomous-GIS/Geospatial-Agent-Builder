"""Small dependency-free checks for explicitly defined choropleth breaks."""
import math
from numbers import Real


def audit_breaks(values, bounds):
    """Count nonmissing numeric values in closed bins defined by increasing bounds.

    bins are (-inf, b0], (b0, b1], ..., (b[n-2], b[n-1]]. Values above
    the final bound are reported separately so an underspecified legend is visible.
    None and float NaN are counted as missing; infinities/non-numeric values fail.
    This audits explicit upper bounds; it does not choose a classification method.
    """
    bounds = list(bounds)
    if not bounds or any(not isinstance(x, Real) or isinstance(x, bool) or not math.isfinite(x) for x in bounds):
        raise ValueError("bounds must be nonempty finite numbers")
    if any(a >= b for a, b in zip(bounds, bounds[1:])):
        raise ValueError("bounds must be strictly increasing")
    counts = [0] * len(bounds)
    missing = 0
    above_max = 0
    observed = []
    for value in values:
        if value is None or (isinstance(value, Real) and not isinstance(value, bool) and math.isnan(value)):
            missing += 1
            continue
        if not isinstance(value, Real) or isinstance(value, bool) or not math.isfinite(value):
            raise ValueError("values must be finite numbers, None, or NaN")
        observed.append(value)
        if value > bounds[-1]:
            above_max += 1
            continue
        for i, upper in enumerate(bounds):
            if value <= upper:
                counts[i] += 1
                break
    return {"counts": counts, "missing": missing, "above_max": above_max,
            "n_valid": len(observed), "minimum": min(observed) if observed else None,
            "maximum": max(observed) if observed else None}
