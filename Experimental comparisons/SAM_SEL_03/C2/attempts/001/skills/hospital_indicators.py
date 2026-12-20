"""Small dependency-free indicator helpers for precomputed impedance data.

Distances are in caller-chosen, consistent units. None means no route/no pair
within the supplied search scope, never missing population or zero impedance.
These helpers do not calculate GIS distances or validate their provenance.
"""
from math import isfinite


def threshold_coverage(populations, nearest_costs, threshold):
    """Return covered population, total population, and share.

    nearest_costs may contain None for unreachable/no eligible facility.
    Populations must already represent the intended, valid denominator.
    """
    if not isfinite(threshold) or threshold < 0:
        raise ValueError("threshold must be finite and nonnegative")
    if len(populations) != len(nearest_costs):
        raise ValueError("populations and nearest_costs must have equal length")
    total = 0.0
    covered = 0.0
    for pop, cost in zip(populations, nearest_costs):
        if not isfinite(pop) or pop < 0:
            raise ValueError("populations must be finite and nonnegative")
        total += pop
        if cost is not None:
            if not isfinite(cost) or cost < 0:
                raise ValueError("costs must be finite and nonnegative or None")
            if cost <= threshold:
                covered += pop
    return {"covered_population": covered, "total_population": total,
            "coverage_share": covered / total if total else None}


def binary_2sfca(populations, supplies, impedance, catchment):
    """Calculate binary 2SFCA scores from demand x facility costs.

    First facility ratio = supply / population within catchment; then sum
    ratios for each demand row. None impedance is unreachable/outside scope.
    Facilities with no catchment demand contribute no defined ratio and are
    omitted. Zero supply contributes zero. Output is one score per demand row.
    """
    if not isfinite(catchment) or catchment < 0:
        raise ValueError("catchment must be finite and nonnegative")
    if len(impedance) != len(populations):
        raise ValueError("impedance row count must match populations")
    if any(not isfinite(x) or x < 0 for x in populations):
        raise ValueError("populations must be finite and nonnegative")
    if any(not isfinite(x) or x < 0 for x in supplies):
        raise ValueError("supplies must be finite and nonnegative")
    n_fac = len(supplies)
    if any(len(row) != n_fac for row in impedance):
        raise ValueError("each impedance row must match number of facilities")
    for row in impedance:
        for cost in row:
            if cost is not None and (not isfinite(cost) or cost < 0):
                raise ValueError("impedance must be finite, nonnegative, or None")
    ratios = []
    for j, supply in enumerate(supplies):
        demand = sum(populations[i] for i, row in enumerate(impedance)
                     if row[j] is not None and row[j] <= catchment)
        ratios.append(supply / demand if demand > 0 else None)
    return [
        sum(ratios[j] for j, cost in enumerate(row)
            if ratios[j] is not None and cost is not None and cost <= catchment)
        for row in impedance]
