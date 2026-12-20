"""Small dependency-free arithmetic helpers for hospital capacity indicators.

These validate arithmetic inputs only; they do not validate source meaning or GIS geometry.
"""
import math


def beds_per_population(beds, population, scale=1000):
    """Return beds per `scale` residents, or None for missing/zero population.

    Negative/non-finite counts or non-positive/non-finite scale are rejected.
    None beds means unknown numerator and returns None.
    """
    if beds is None or population is None:
        return None
    b, p, k = float(beds), float(population), float(scale)
    if not all(math.isfinite(x) for x in (b, p, k)):
        raise ValueError("inputs must be finite numbers")
    if b < 0 or p < 0:
        raise ValueError("beds and population must be non-negative")
    if k <= 0:
        raise ValueError("scale must be positive")
    if p == 0:
        return None
    return b / p * k


def two_sfca(supply, demand, distances, catchment, weights=None):
    """Compute binary or supplied-weight two-step floating catchment scores.

    `distances[i][j]` is impedance from population origin i to facility j;
    None denotes unreachable. With no `weights`, weight=1 within `catchment`
    and 0 otherwise. Optional weights[i][j] are nonnegative impedance weights;
    they are set to zero outside the threshold (and for None distances).
    Returns (facility_supply_demand_ratios, origin_access_scores). This is
    potential accessibility, not an assignment of beds to patients.
    """
    s = [float(x) for x in supply]
    d = [float(x) for x in demand]
    c = float(catchment)
    if not math.isfinite(c) or c < 0:
        raise ValueError("catchment must be finite and non-negative")
    if any(not math.isfinite(x) or x < 0 for x in s+d):
        raise ValueError("supply and demand must be finite and non-negative")
    if len(distances) != len(d) or any(len(row) != len(s) for row in distances):
        raise ValueError("distance matrix shape must be origins x facilities")
    if weights is not None and (len(weights) != len(d) or any(len(row) != len(s) for row in weights)):
        raise ValueError("weight matrix shape must match distances")

    w = []
    for i, row in enumerate(distances):
        wr = []
        for j, val in enumerate(row):
            if val is None:
                dist = None
            else:
                dist = float(val)
                if not math.isfinite(dist) or dist < 0:
                    raise ValueError("distances must be finite, non-negative or None")
            wij = 0.0
            if dist is not None and dist <= c:
                wij = 1.0 if weights is None else float(weights[i][j])
                if not math.isfinite(wij) or wij < 0:
                    raise ValueError("weights must be finite and non-negative")
            wr.append(wij)
        w.append(wr)

    ratios = []
    for j, sj in enumerate(s):
        denominator = sum(d[i] * w[i][j] for i in range(len(d)))
        ratios.append(sj / denominator if denominator > 0 else 0.0)
    scores = [sum(ratios[j] * w[i][j] for j in range(len(s))) for i in range(len(d))]
    return ratios, scores
