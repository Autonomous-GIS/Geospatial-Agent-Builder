"""Small, dependency-free proportional area scale helper for Matplotlib scatter."""
import math

def proportional_marker_areas(values, max_area_pt2=900.0):
    """Return marker areas (Matplotlib scatter ``s`` values) proportional to values.

    ``values`` must be finite, nonnegative numbers; handle nulls and sign before
    calling. ``max_area_pt2`` is the marker area assigned to the largest value.
    If all values are zero, all returned areas are zero.
    """
    try:
        max_area_pt2 = float(max_area_pt2)
    except (TypeError, ValueError) as exc:
        raise ValueError("max_area_pt2 must be finite and positive") from exc
    if not math.isfinite(max_area_pt2) or max_area_pt2 <= 0:
        raise ValueError("max_area_pt2 must be finite and positive")
    try:
        vals = [float(v) for v in values]
    except (TypeError, ValueError) as exc:
        raise ValueError("values must be finite numbers; handle missing values first") from exc
    if any(not math.isfinite(v) for v in vals):
        raise ValueError("values must be finite; handle missing values first")
    if any(v < 0 for v in vals):
        raise ValueError("negative values need a separate sign treatment")
    vmax = max(vals, default=0.0)
    if vmax == 0:
        return [0.0 for _ in vals]
    return [max_area_pt2 * v / vmax for v in vals]
