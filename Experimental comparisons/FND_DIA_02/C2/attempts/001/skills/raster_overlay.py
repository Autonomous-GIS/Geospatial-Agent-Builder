"""Small NumPy helper for complete-case weighted raster overlays.

Inputs must already be on the exact same spatial grid. `valid_masks`, when
provided, use True for valid (not NumPy masked-array's inverse `.mask`);
NumPy masked-array masks are also honored automatically. Returns (float64 values, boolean valid mask); invalid output values are zero
placeholders and MUST be ignored using the returned mask.
"""
from collections.abc import Sequence
import numpy as np


def weighted_sum(arrays: Sequence, weights: Sequence, valid_masks=None):
    """Calculate sum(weight[i] * arrays[i]) on the intersection of valid cells.

    This function does not normalize weights or criteria, align/reproject
    inputs, or choose domain-appropriate weights. Non-finite inputs are invalid.
    """
    if len(arrays) == 0:
        raise ValueError("at least one array is required")
    if len(weights) != len(arrays):
        raise ValueError("weights and arrays must have equal length")
    w = np.asarray(weights, dtype=np.float64)
    if w.ndim != 1 or not np.all(np.isfinite(w)):
        raise ValueError("weights must be a finite one-dimensional sequence")
    values = [np.asarray(np.ma.getdata(a), dtype=np.float64) for a in arrays]
    intrinsic = [~np.ma.getmaskarray(a) if np.ma.isMaskedArray(a)
                 else np.ones(np.shape(a), dtype=bool) for a in arrays]
    shape = values[0].shape
    if any(a.shape != shape for a in values):
        raise ValueError("all arrays must have exactly the same shape")
    if valid_masks is None:
        masks = intrinsic
    else:
        if len(valid_masks) != len(values):
            raise ValueError("valid_masks and arrays must have equal length")
        supplied = [np.asarray(m, dtype=bool) for m in valid_masks]
        if any(m.shape != shape for m in supplied):
            raise ValueError("each validity mask must match the array shape")
        masks = [m & base for m, base in zip(supplied, intrinsic)]
    valid = np.logical_and.reduce([m & np.isfinite(a) for m, a in zip(masks, values)])
    out = np.zeros(shape, dtype=np.float64)
    if np.any(valid):
        # Sum each layer only on valid cells; masked NaNs cannot contaminate output.
        for wi, a in zip(w, values):
            out[valid] += wi * a[valid]
    return out, valid
