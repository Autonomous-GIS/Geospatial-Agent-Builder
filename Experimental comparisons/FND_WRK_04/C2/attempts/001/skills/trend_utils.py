"""Small, dependency-free descriptive helper for Theil-Sen slope only."""
from math import isfinite
from statistics import median

def theil_sen_slope(x, y):
    """Median pairwise slope for numeric x and y; None/nonfinite pairs are skipped; malformed nonnumeric values are rejected.

    x must be unique among valid observations. Units are y-units per x-unit.
    This function does not calculate a test, confidence interval, seasonal slope,
    or autocorrelation correction.
    """
    if len(x) != len(y):
        raise ValueError("x and y must have equal length")
    points=[]
    for xi, yi in zip(x, y):
        if xi is None or yi is None:
            continue
        try:
            xf, yf = float(xi), float(yi)
        except (TypeError, ValueError) as exc:
            raise ValueError("observations must be numeric or missing") from exc
        if isfinite(xf) and isfinite(yf):
            points.append((xf, yf))
    if len(points) < 2:
        raise ValueError("at least two finite observations required")
    xs=[point[0] for point in points]
    if len(set(xs)) != len(xs):
        raise ValueError("x values must be unique among finite observations")
    slopes=[(y2-y1)/(x2-x1) for i,(x1,y1) in enumerate(points)
            for x2,y2 in points[i+1:]]
    return median(slopes)

def checked_result(x, y):
    """Test-friendly wrapper that serializes validation errors as results."""
    try:
        return {"slope": theil_sen_slope(x, y)}
    except ValueError as exc:
        return {"error": str(exc)}
