"""Small numerical QA helpers for already aligned raster arrays.

These helpers do not check CRS, grid alignment, units, or nodata semantics.
The caller must provide arrays on the same grid and an explicit joint-valid mask.
"""
import numpy as np

def compare_valid_arrays(reference, output, valid, *, atol=0.0, rtol=0.0):
    """Compare same-shaped arrays on an explicit validity mask.

    Returns counts and error metrics; raises on shape mismatch, invalid tolerance,
    empty comparison set, or non-finite values marked valid. Tolerance follows
    ``abs(output-reference) <= atol + rtol*abs(reference)``.
    """
    ref = np.asarray(reference)
    out = np.asarray(output)
    mask = np.asarray(valid, dtype=bool)
    if ref.shape != out.shape or ref.shape != mask.shape:
        return {"error": "shape_mismatch"}
    if atol < 0 or rtol < 0:
        return {"error": "negative_tolerance"}
    if not mask.any():
        return {"error": "empty_valid_footprint"}
    r = ref[mask].astype(np.float64, copy=False)
    o = out[mask].astype(np.float64, copy=False)
    if not np.isfinite(r).all() or not np.isfinite(o).all():
        return {"error": "nonfinite_valid_value"}
    err = np.abs(o-r)
    within = err <= (atol + rtol*np.abs(r))
    return {
        "valid_count": int(mask.sum()),
        "within_tolerance_count": int(within.sum()),
        "all_within_tolerance": bool(within.all()),
        "max_absolute_error": float(err.max()),
        "mean_absolute_error": float(err.mean()),
        "exact_count": int((err == 0).sum()),
    }
