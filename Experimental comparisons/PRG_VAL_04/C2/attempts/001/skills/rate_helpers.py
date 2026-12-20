"""Small pure-Python helpers for demographic rate calculations."""
from math import isfinite


def _number(x, name):
    if x is None or isinstance(x, bool):
        raise ValueError(f"{name} must be a finite number, not missing")
    try:
        value = float(x)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not isfinite(value):
        raise ValueError(f"{name} must be finite")
    return value


def pooled_rate(events, population, scale=100_000):
    """Return scale * sum(events) / sum(population); inputs are aligned sequences."""
    if len(events) == 0 or len(events) != len(population):
        raise ValueError("events and population must be nonempty and equal length")
    e = [_number(x, "event count") for x in events]
    n = [_number(x, "population") for x in population]
    s = _number(scale, "scale")
    if any(x < 0 for x in e) or any(x < 0 for x in n):
        raise ValueError("counts and denominators must be nonnegative")
    total_n = sum(n)
    if total_n <= 0 or s <= 0:
        raise ValueError("total denominator and scale must be positive")
    return s * sum(e) / total_n


def direct_standardized_rate(events_by_age, population_by_age, standard_weights, scale=100_000):
    """Directly standardize aligned age-specific rates using weights summing to 1."""
    if not events_by_age or len(events_by_age) != len(population_by_age) or len(events_by_age) != len(standard_weights):
        raise ValueError("age-specific inputs must be nonempty and equal length")
    events = [_number(x, "event count") for x in events_by_age]
    population = [_number(x, "population") for x in population_by_age]
    weights = [_number(x, "standard weight") for x in standard_weights]
    s = _number(scale, "scale")
    if any(x < 0 for x in events) or any(x <= 0 for x in population):
        raise ValueError("events must be nonnegative and each age-group denominator positive")
    if any(x < 0 for x in weights) or abs(sum(weights) - 1.0) > 1e-9:
        raise ValueError("standard weights must be nonnegative and sum to 1")
    if s <= 0:
        raise ValueError("scale must be positive")
    return s * sum(w * e / n for e, n, w in zip(events, population, weights))
