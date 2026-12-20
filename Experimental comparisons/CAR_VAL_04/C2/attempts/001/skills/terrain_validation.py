"""Small, dependency-light summaries for already aligned terrain residuals.

This helper does not assess checkpoint suitability, CRS alignment, or compliance.
"""
import numpy as np

def residual_summary(residuals, valid=None):
    """Summarize finite signed residuals (candidate minus reference).

    Parameters
    ----------
    residuals : array-like
        Residuals in one consistent vertical unit.
    valid : array-like of bool, optional
        Additional inclusion mask; True means include. Must broadcast to the
        residual array shape. NaN and +/-inf are always excluded.

    Returns a JSON-serializable dict. Empty input returns n=0 and null metrics.
    RMSE is sqrt(mean(error**2)); standard deviation is sample SD (ddof=1),
    null for fewer than two observations. p95_abs is NumPy's 95th percentile
    of absolute residuals.
    """
    values = np.asarray(residuals, dtype=np.float64)
    include = np.isfinite(values)
    if valid is not None:
        include &= np.broadcast_to(np.asarray(valid, dtype=bool), values.shape)
    x = values[include].ravel()
    n = int(x.size)
    if not n:
        return {"n": 0, "bias": None, "median": None, "rmse": None,
                "mae": None, "sd": None, "p95_abs": None}
    return {"n": n,
            "bias": float(np.mean(x)),
            "median": float(np.median(x)),
            "rmse": float(np.sqrt(np.mean(x * x))),
            "mae": float(np.mean(np.abs(x))),
            "sd": float(np.std(x, ddof=1)) if n > 1 else None,
            "p95_abs": float(np.percentile(np.abs(x), 95))}
