"""Small pure-Python 2SFCA calculator for a precomputed origin-facility cost table.

This is not a routing engine: callers must supply trustworthy costs and define
a catchment/weight function appropriate to their study.
"""
from collections import defaultdict
from math import isfinite


def two_sfca(origin_population, facility_supply, costs, catchment, weights=None):
    """Return (origin_access, facility_supply_demand_ratio).

    `costs` contains (origin_id, facility_id, nonnegative_cost) rows. Only
    pairs with cost <= catchment are used. `weights`, if provided, is an iterable of (origin_id, facility_id, value)
    rows; omitted pairs get weight 1.
    Basic 2SFCA uses unit weights. Zero-demand facility ratios are None;
    origins with no contributing facility receive score 0.
    """
    if not isfinite(catchment) or catchment < 0:
        raise ValueError("catchment must be a finite nonnegative number")
    for name, values in (("origin_population", origin_population),
                         ("facility_supply", facility_supply)):
        for key, value in values.items():
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name}[{key!r}] must be finite and nonnegative")
    weight_rows = [] if weights is None else list(weights)
    weight_lookup = {}
    for origin_id, facility_id, value in weight_rows:
        pair = (origin_id, facility_id)
        if pair in weight_lookup:
            raise ValueError("duplicate weight pair")
        if not isfinite(value) or value < 0:
            raise ValueError("weight must be finite and nonnegative")
        weight_lookup[pair] = value
    pairs = {}
    for origin_id, facility_id, cost in costs:
        if origin_id not in origin_population or facility_id not in facility_supply:
            raise ValueError("cost row references unknown origin or facility")
        if not isfinite(cost) or cost < 0:
            raise ValueError("cost must be finite and nonnegative")
        pair = (origin_id, facility_id)
        if pair in pairs:
            raise ValueError("duplicate origin-facility cost pair")
        weight = weight_lookup.get(pair, 1.0)
        if cost <= catchment:
            pairs[pair] = (cost, weight)
    demand = defaultdict(float)
    for (origin_id, facility_id), (_, weight) in pairs.items():
        demand[facility_id] += origin_population[origin_id] * weight
    ratios = {facility_id: (supply / demand[facility_id] if demand[facility_id] > 0 else None)
              for facility_id, supply in facility_supply.items()}
    access = {origin_id: 0.0 for origin_id in origin_population}
    for (origin_id, facility_id), (_, weight) in pairs.items():
        ratio = ratios[facility_id]
        if ratio is not None:
            access[origin_id] += ratio * weight
    return access, ratios
