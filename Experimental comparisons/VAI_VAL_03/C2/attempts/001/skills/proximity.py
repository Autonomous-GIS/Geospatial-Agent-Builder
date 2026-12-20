"""Small dependency-free helpers for hospital proximity summaries."""
import math


def _finite_number(value, name, *, allow_none=False):
    if value is None and allow_none:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric or None") from exc
    if not math.isfinite(number):
        if allow_none:
            return None
        raise ValueError(f"{name} must be finite")
    return number


def summarize_threshold(distances, population, threshold):
    """Summarize a distance threshold with unknown distances kept explicit.

    ``distances`` and ``population`` must align row-for-row. Distances are in
    one consistent unit and missing/nonfinite distances mean unknown or
    unreachable, not zero. Population weights may be None (excluded from
    weighted calculations) but otherwise must be finite and nonnegative.
    The threshold is inclusive. Weighted share uses only population with a
    known distance; ``population_unknown_distance`` exposes omitted weight.
    """
    dists = list(distances)
    pops = list(population)
    if len(dists) != len(pops):
        raise ValueError("distances and population must have equal lengths")
    cutoff = _finite_number(threshold, "threshold")
    if cutoff < 0:
        raise ValueError("threshold must be nonnegative")

    norm_dists = []
    norm_pops = []
    for d, w in zip(dists, pops):
        dist = _finite_number(d, "distance", allow_none=True)
        if dist is not None and dist < 0:
            raise ValueError("distances must be nonnegative")
        weight = _finite_number(w, "population", allow_none=True)
        if weight is not None and weight < 0:
            raise ValueError("population weights must be nonnegative")
        norm_dists.append(dist)
        norm_pops.append(weight)

    known = [d is not None for d in norm_dists]
    n_known = sum(known)
    n_within = sum(ok and d <= cutoff for ok, d in zip(known, norm_dists))
    all_population = sum(w for w in norm_pops if w is not None)
    known_population = sum(w for ok, w in zip(known, norm_pops) if ok and w is not None)
    unknown_population = sum(w for ok, w in zip(known, norm_pops) if not ok and w is not None)
    within_population = sum(
        w for ok, d, w in zip(known, norm_dists, norm_pops)
        if ok and d <= cutoff and w is not None
    )
    return {
        "n_origins": len(norm_dists),
        "n_with_distance": n_known,
        "n_unknown_distance": len(norm_dists) - n_known,
        "origins_within": n_within,
        "origin_share_within_known": n_within / n_known if n_known else None,
        "population_total_known": all_population,
        "population_known_distance": known_population,
        "population_unknown_distance": unknown_population,
        "population_within": within_population,
        "population_share_within_known_distance": (
            within_population / known_population if known_population else None
        ),
    }
