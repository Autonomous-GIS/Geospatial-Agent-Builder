"""Small arithmetic helper for area-weighted population allocation.

Geometric intersections, CRS suitability and source coverage must be checked
by the caller. Areas must be measured in the same appropriate area units.
"""
import math

def areal_weighted_count(population, intersection_area, source_area):
    """Allocate a polygon total by intersected-area fraction.

    Assumes uniform population within the source polygon; returns a possibly
    fractional estimate. Rejects invalid inputs rather than silently masking
    data errors.
    """
    values = (population, intersection_area, source_area)
    try:
        population, intersection_area, source_area = map(float, values)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("population and areas must be finite numbers") from exc
    if not all(math.isfinite(v) for v in (population, intersection_area, source_area)):
        raise ValueError("population and areas must be finite numbers")
    if population < 0 or intersection_area < 0 or source_area <= 0:
        raise ValueError("population must be nonnegative; intersection >= 0; source area > 0")
    # Permit tiny floating-point overlay overshoots, but never substantial overlap.
    tol = 1e-10 * max(source_area, 1.0)
    if intersection_area > source_area + tol:
        raise ValueError("intersection area exceeds source area")
    fraction = min(intersection_area / source_area, 1.0)
    return population * fraction


def allocation_outcome(population, intersection_area, source_area):
    """JSON-friendly test/audit wrapper; production callers may use the raising API."""
    try:
        return {"value": areal_weighted_count(population, intersection_area, source_area)}
    except ValueError:
        return {"error": "ValueError"}
