"""Small, grid-agnostic aggregation helpers; see SKILL.md for spatial caveats."""
import numpy as np


def masked_weighted_mean(data, valid=None, weights=None, axis=0):
    """Return JSON-friendly (mean, count, weight_sum) over valid samples.

    `data` is a numeric array; `valid`, when given, must have the same shape.
    `weights` must be broadcastable to data, finite, and nonnegative. Nonfinite
    data and zero-weight observations are excluded. Output cells with no
    contributing observations are None. This does not calculate geospatial
    overlap or area weights: callers must supply scientifically appropriate
    weights on already comparable supports.
    """
    x = np.asarray(data, dtype=np.float64)
    if x.ndim == 0:
        raise ValueError("data must have at least one dimension")
    ok = np.isfinite(x)
    if valid is not None:
        v = np.asarray(valid, dtype=bool)
        if v.shape != x.shape:
            raise ValueError("valid must have the same shape as data")
        ok &= v
    if weights is None:
        w = np.ones(x.shape, dtype=np.float64)
    else:
        raw_w = np.asarray(weights, dtype=np.float64)
        if not np.all(np.isfinite(raw_w)) or np.any(raw_w < 0):
            raise ValueError("weights must be finite and nonnegative")
        try:
            w = np.broadcast_to(raw_w, x.shape)
        except ValueError as e:
            raise ValueError("weights must be broadcastable to data") from e
    ok &= w > 0
    numer = np.sum(np.where(ok, x * w, 0.0), axis=axis, dtype=np.float64)
    denom = np.sum(np.where(ok, w, 0.0), axis=axis, dtype=np.float64)
    count = np.sum(ok, axis=axis)
    means = np.full(np.shape(denom), np.nan, dtype=np.float64)
    np.divide(numer, denom, out=means, where=denom > 0)
    def clean(a):
        return np.asarray(a).tolist()
    def nullify(a):
        arr = np.asarray(a)
        return np.where(np.isfinite(arr), arr, None).tolist()
    return {"mean": nullify(means), "count": clean(count), "weight_sum": clean(denom)}
