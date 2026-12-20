"""Small, dependency-free arithmetic helpers for developed-land summaries.

These functions do not inspect geometries, CRS, masks, class legends, or AOIs.
Callers must establish valid area units and correct spatial accounting first.
"""
from math import isfinite, isnan
from typing import Iterable, Any


def _nonnegative_finite(value: float, name: str) -> float:
    value = float(value)
    if not isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative")
    return value


def raster_class_area(values: Iterable[Any], target_codes: Iterable[Any],
                      pixel_area: float, nodata: Any = None) -> dict:
    """Count target and valid cells and area for a constant-area raster grid.

    None, an explicitly supplied nodata value, and floating NaN cells are omitted.
    `pixel_area` and returned area use caller-supplied squared map/ground units.
    This is not a fractional AOI-edge estimator or a class-definition validator.
    """
    pixel_area = _nonnegative_finite(pixel_area, "pixel_area")
    if pixel_area == 0:
        raise ValueError("pixel_area must be greater than zero")
    targets = set(target_codes)
    if not targets:
        raise ValueError("target_codes must not be empty")
    valid_count = target_count = 0
    for value in values:
        if value is None or (isinstance(value, float) and isnan(value)):
            continue
        try:
            if nodata is not None and value == nodata:
                continue
        except (TypeError, ValueError):
            pass
        valid_count += 1
        if value in targets:
            target_count += 1
    return {"developed_pixels": target_count, "valid_pixels": valid_count,
            "area": target_count * pixel_area}


def area_share_percent(developed_area: float, denominator_area: float) -> float:
    """Compute 100 * developed area / stated positive-area denominator."""
    developed_area = _nonnegative_finite(developed_area, "developed_area")
    denominator_area = _nonnegative_finite(denominator_area, "denominator_area")
    if denominator_area == 0:
        raise ValueError("denominator_area must be greater than zero")
    return 100.0 * developed_area / denominator_area


def area_change(baseline: float, current: float) -> dict:
    """Return absolute and relative change; relative is None for zero baseline."""
    baseline = _nonnegative_finite(baseline, "baseline")
    current = _nonnegative_finite(current, "current")
    absolute = current - baseline
    relative = None if baseline == 0 else 100.0 * absolute / baseline
    return {"absolute_change": absolute, "relative_change_percent": relative}
