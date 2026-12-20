"""Small dependency-free helper for population-weighted cost-threshold coverage."""
from math import isfinite


def population_coverage(populations, costs, cutoff):
    """Return covered population and explicit missing-cost accounting.

    populations and costs are parallel sequences; cost None denotes unknown or
    unroutable, not zero. Costs and cutoff must use the same nonnegative unit.
    coverage_lower_bound uses the full population denominator and counts unknown
    costs as not demonstrated covered; coverage_among_resolved excludes unknowns.
    """
    if len(populations) != len(costs):
        raise ValueError("populations and costs must have equal length")
    if not isinstance(cutoff, (int, float)) or not isfinite(cutoff) or cutoff < 0:
        raise ValueError("cutoff must be a finite nonnegative number")
    total = covered = unresolved = resolved_population = 0.0
    for pop, cost in zip(populations, costs):
        if not isinstance(pop, (int, float)) or not isfinite(pop) or pop < 0:
            raise ValueError("population weights must be finite and nonnegative")
        total += pop
        if cost is None:
            unresolved += pop
            continue
        if not isinstance(cost, (int, float)) or not isfinite(cost) or cost < 0:
            raise ValueError("costs must be finite and nonnegative, or None")
        resolved_population += pop
        if cost <= cutoff:
            covered += pop
    return {
        "covered_population": covered,
        "total_population": total,
        "unresolved_population": unresolved,
        "coverage_lower_bound": covered / total if total else None,
        "coverage_among_resolved": covered / resolved_population if resolved_population else None,
    }
