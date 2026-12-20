import math
from typing import Iterable, Optional


def weighted_coverage(
    distances: Iterable[Optional[float]],
    population: Iterable[float],
    threshold: float,
) -> dict:
    """Return population-weighted coverage for origin-level nearest costs.

    Missing/None/NaN distance is treated as unreachable and remains in the
    denominator. Population must be complete, finite, and nonnegative. Units
    of distances and threshold must be identical.
    """
    ds = list(distances)
    ps = list(population)
    if len(ds) != len(ps):
        raise ValueError("distances and population must have equal length")
    if not math.isfinite(float(threshold)) or threshold < 0:
        raise ValueError("threshold must be finite and nonnegative")

    total = 0.0
    covered = 0.0
    unreachable = 0.0
    for d, p in zip(ds, ps):
        p = float(p)
        if not math.isfinite(p) or p < 0:
            raise ValueError("population values must be finite and nonnegative")
        total += p
        missing = d is None
        if not missing:
            d = float(d)
            missing = math.isnan(d)
            if not missing and (not math.isfinite(d) or d < 0):
                raise ValueError("distances must be finite and nonnegative, or missing")
        if missing:
            unreachable += p
        elif d <= threshold:
            covered += p
    return {
        "total_population": total,
        "covered_population": covered,
        "coverage_fraction": covered / total if total else None,
        "unreachable_population": unreachable,
    }
