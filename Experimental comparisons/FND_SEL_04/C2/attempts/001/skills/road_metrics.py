"""Small dependency-free helpers for common road-supply ratios.

Inputs must already be measured/aggregated consistently by the caller.
None indicates an undefined or unavailable value, never an observed zero.
"""
from math import isfinite


def _checked(value, name):
    if value is None:
        return None
    try:
        x = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite nonnegative number or None") from exc
    if not isfinite(x) or x < 0:
        raise ValueError(f"{name} must be a finite nonnegative number or None")
    return x


def road_density_km_per_100_km2(length_km, area_km2):
    """Return included road km per 100 km²; return None if input is missing/zero area."""
    length = _checked(length_km, "length_km")
    area = _checked(area_km2, "area_km2")
    if length is None or area is None or area == 0:
        return None
    return 100.0 * length / area


def road_length_km_per_1000_people(length_km, population):
    """Return road km per 1,000 people; return None if input is missing/zero population."""
    length = _checked(length_km, "length_km")
    pop = _checked(population, "population")
    if length is None or pop is None or pop == 0:
        return None
    return 1000.0 * length / pop


def class_share(class_length_km, denominator_length_km):
    """Return class share as a fraction; denominator must be explicitly supplied.

    Raises if the class numerator exceeds total denominator (likely overlapping or
    inconsistent class definitions). For overlapping categories, use another
    explicitly designed measure rather than interpreting this as a share.
    """
    part = _checked(class_length_km, "class_length_km")
    total = _checked(denominator_length_km, "denominator_length_km")
    if part is None or total is None or total == 0:
        return None
    if part > total:
        raise ValueError("class length cannot exceed denominator for a share")
    return part / total
