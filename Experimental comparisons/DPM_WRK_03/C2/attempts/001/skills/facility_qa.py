"""Small, context-free checks for tabular longitude/latitude coordinates.

This helper finds obvious coordinate issues; it does not infer a CRS or certify
that a valid point is correctly located. Region bounds must be supplied by caller.
"""
import math


def coordinate_issues(lon, lat, region_bounds=None):
    """Return ordered issue codes for a longitude/latitude pair.

    ``region_bounds`` is optional ``(min_lon, min_lat, max_lon, max_lat)`` in
    decimal degrees. A (0, 0) point is flagged as suspicious, not rejected.
    Values are not swapped or repaired.
    """
    if region_bounds is not None:
        if len(region_bounds) != 4:
            raise ValueError("region_bounds must be (min_lon, min_lat, max_lon, max_lat)")
        try:
            xmin, ymin, xmax, ymax = map(float, region_bounds)
        except (TypeError, ValueError):
            raise ValueError("region_bounds must contain finite numeric values")
        if not all(map(math.isfinite, (xmin, ymin, xmax, ymax))):
            raise ValueError("region_bounds must contain finite numeric values")
        if not (-180 <= xmin <= xmax <= 180 and -90 <= ymin <= ymax <= 90):
            raise ValueError("region_bounds must be ordered within geographic coordinate ranges")

    issues = []
    raw = (lon, lat)
    parsed = []
    missing = False
    bad_value = False
    for value in raw:
        if value is None or (isinstance(value, str) and not value.strip()):
            parsed.append(None)
            missing = True
            continue
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError):
            parsed.append(None)
            bad_value = True
            continue
        if not math.isfinite(number):
            parsed.append(None)
            bad_value = True
            issues.append("non_finite")
        else:
            parsed.append(number)

    if missing:
        issues.append("missing_coordinate")
    if bad_value and "non_finite" not in issues:
        issues.append("non_numeric")
    if any(value is None for value in parsed):
        return issues

    x, y = parsed
    if not -180 <= x <= 180:
        issues.append("longitude_out_of_range")
    if not -90 <= y <= 90:
        issues.append("latitude_out_of_range")
    if not issues and x == 0 and y == 0:
        issues.append("zero_zero_suspect")
    if region_bounds is not None and not any(
        issue in issues for issue in ("longitude_out_of_range", "latitude_out_of_range")
    ):
        if not (xmin <= x <= xmax and ymin <= y <= ymax):
            issues.append("outside_expected_bounds")
    return issues
