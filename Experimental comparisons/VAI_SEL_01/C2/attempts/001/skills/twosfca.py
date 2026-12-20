"""Small, dependency-free weighted 2SFCA reference implementation."""
from math import isfinite


def weighted_2sfca(supply, demand, travel, cutoff, decay=None):
    """Compute weighted 2SFCA from complete OD travel data.

    supply: {provider_id: nonnegative capacity}
    demand: {origin_id: nonnegative population/need}
    travel: {(origin_id, provider_id): nonnegative impedance or None}
           None means the OD route was explicitly evaluated but unreachable.
    cutoff: inclusive maximum impedance in same units as travel.
    decay: optional callable impedance -> weight in [0, 1]; defaults to 1.

    Returns dicts provider_ratio and accessibility. A provider ratio is None
    when its weighted catchment demand is zero (undefined, not zero supply).
    This helper requires an explicit entry for every origin-provider pair so
    incomplete routing coverage cannot silently masquerade as no access.
    """
    def nonnegative_finite(value, label):
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{label} must be numeric")
        if not isfinite(value) or value < 0:
            raise ValueError(f"{label} must be finite and nonnegative")
        return value

    cutoff = nonnegative_finite(cutoff, "cutoff")
    supply = {k: nonnegative_finite(v, f"supply[{k!r}]") for k, v in supply.items()}
    demand = {k: nonnegative_finite(v, f"demand[{k!r}]") for k, v in demand.items()}
    expected = {(i, j) for i in demand for j in supply}
    if set(travel) != expected:
        missing, extra = expected - set(travel), set(travel) - expected
        raise ValueError(f"travel OD keys mismatch: {len(missing)} missing, {len(extra)} extra")

    weights = {}
    for pair, raw in travel.items():
        if raw is None:
            weights[pair] = 0.0
            continue
        t = nonnegative_finite(raw, f"travel{pair!r}")
        if t > cutoff:
            weights[pair] = 0.0
        else:
            w = 1.0 if decay is None else float(decay(t))
            if not isfinite(w) or not 0.0 <= w <= 1.0:
                raise ValueError("decay weights must be finite and in [0, 1]")
            weights[pair] = w

    ratios = {}
    for j, cap in supply.items():
        denom = sum(demand[i] * weights[i, j] for i in demand)
        ratios[j] = None if denom == 0 else cap / denom
    scores = {
        i: sum((ratios[j] or 0.0) * weights[i, j] for j in supply)
        for i in demand
    }
    return {"provider_ratio": ratios, "accessibility": scores}


def weighted_2sfca_rows(supply, demand, od_rows, cutoff, decay=None):
    """JSON-friendly adapter: OD rows are [origin_id, provider_id, impedance]."""
    travel = {}
    for row in od_rows:
        if len(row) != 3:
            raise ValueError("each OD row must contain origin, provider, impedance")
        key = (row[0], row[1])
        if key in travel:
            raise ValueError(f"duplicate OD pair: {key!r}")
        travel[key] = row[2]
    return weighted_2sfca(supply, demand, travel, cutoff, decay)
