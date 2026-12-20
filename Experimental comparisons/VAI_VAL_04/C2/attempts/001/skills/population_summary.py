"""Summarize population using one precomputed nearest distance per source unit."""
from math import isfinite


def summarize_nearest_population(population, nearest_distance, thresholds):
    """Return cumulative unique-population totals and mutually-exclusive bands.

    `population` and `nearest_distance` are aligned sequences. Distances are in
    the same units as thresholds; None means no eligible facility within the
    computed search extent. Threshold bounds are inclusive; bands are
    [0,t0], (t0,t1], ... and uncovered is distance None or greater than last.
    This function does not calculate GIS distances or resolve source overlap.
    """
    if len(population) != len(nearest_distance):
        raise ValueError("population and nearest_distance lengths differ")
    ts = list(thresholds)
    if any(not isinstance(t, (int, float)) or not isfinite(t) or t < 0 for t in ts):
        raise ValueError("thresholds must be finite nonnegative numbers")
    if any(a >= b for a, b in zip(ts, ts[1:])):
        raise ValueError("thresholds must be strictly increasing")
    rows = []
    for pop, dist in zip(population, nearest_distance):
        if not isinstance(pop, (int, float)) or not isfinite(pop) or pop < 0:
            raise ValueError("population must be finite and nonnegative")
        if dist is not None and (not isinstance(dist, (int, float)) or not isfinite(dist) or dist < 0):
            raise ValueError("distances must be finite nonnegative numbers or None")
        rows.append((pop, dist))
    total = sum(pop for pop, _ in rows)
    cumulative = [sum(pop for pop, d in rows if d is not None and d <= t) for t in ts]
    bands = []
    lower = 0
    for i, upper in enumerate(ts):
        count = sum(pop for pop, d in rows if d is not None and (d <= upper if i == 0 else lower < d <= upper))
        bands.append({"lower_exclusive": None if i == 0 else lower, "upper_inclusive": upper, "population": count})
        lower = upper
    uncovered = sum(pop for pop, d in rows if d is None or (ts and d > ts[-1]))
    if not ts:
        uncovered = total
    if abs(sum(b["population"] for b in bands) + uncovered - total) > 1e-9 * max(1, total):
        raise ArithmeticError("population conservation check failed")
    return {"eligible_population": total, "cumulative": cumulative, "bands": bands,
            "uncovered": uncovered,
            "percent_cumulative": [100 * x / total if total else None for x in cumulative]}
