"""Small, dependency-light helpers for raster validation summaries."""
import math
import numpy as np


def grid_matches(left, right, *, transform_atol=0.0):
    """Compare CRS, shape, and all six affine terms from metadata mappings.

    Mapping keys: crs (comparable values), width, height, transform (6 numbers).
    transform_atol is an explicit absolute tolerance in CRS coordinate units.
    It is not a general recommendation: exact-grid checks should normally use 0.
    """
    if transform_atol < 0:
        raise ValueError("transform_atol must be nonnegative")
    for key in ("crs", "width", "height"):
        if left.get(key) != right.get(key):
            return False
    a, b = left.get("transform"), right.get("transform")
    try:
        if a is None or b is None or len(a) != 6 or len(b) != 6:
            return False
        return all(math.isfinite(float(x)) and math.isfinite(float(y)) and
                   abs(float(x) - float(y)) <= transform_atol
                   for x, y in zip(a, b))
    except (TypeError, ValueError):
        return False


def summarize_array(data, valid_mask=None):
    """Summarize a band array; valid_mask True means usable (not NumPy mask polarity).

    Counts unmasked/non-invalid cells, nonfinite usable cells, and finite extrema.
    Does not infer nodata, scale/offset, units, or domain-specific validity.
    """
    arr = np.asarray(data)
    if arr.dtype.kind not in "biuf":
        raise TypeError("data must have a real numeric dtype")
    if valid_mask is None:
        valid = np.ones(arr.shape, dtype=bool)
    else:
        valid = np.asarray(valid_mask, dtype=bool)
        if valid.shape != arr.shape:
            raise ValueError("valid_mask shape must match data")
    selected = arr[valid]
    finite_mask = np.isfinite(selected)
    finite = selected[finite_mask]
    return {
        "valid_count": int(selected.size),
        "finite_count": int(finite.size),
        "nonfinite_count": int(selected.size - finite.size),
        "min": None if finite.size == 0 else float(finite.min()),
        "max": None if finite.size == 0 else float(finite.max()),
    }
