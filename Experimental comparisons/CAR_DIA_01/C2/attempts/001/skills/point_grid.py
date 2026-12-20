"""Small known-answer helper for counting projected points in a fixed grid."""
import numpy as np


def point_grid(x, y, x_edges, y_edges, weights=None):
    """Count points in half-open rectangular cells (last edge inclusive).

    Coordinates and edge values must use the same suitable projected CRS/units.
    Non-finite coordinates and finite points outside the grid are excluded and
    reported. If weights are provided, all weights for included points must be
    finite; weighted sums are returned separately from counts.
    Arrays are indexed [x_cell, y_cell]. This utility creates no GIS geometries.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    xe = np.asarray(x_edges, dtype=float)
    ye = np.asarray(y_edges, dtype=float)
    if x.ndim != 1 or y.ndim != 1 or len(x) != len(y):
        raise ValueError("x and y must be one-dimensional arrays of equal length")
    for name, edge in (("x_edges", xe), ("y_edges", ye)):
        if edge.ndim != 1 or len(edge) < 2 or not np.isfinite(edge).all() or not np.all(np.diff(edge) > 0):
            raise ValueError(f"{name} must be finite, one-dimensional, and strictly increasing")
    coord_ok = np.isfinite(x) & np.isfinite(y)
    in_grid = (coord_ok & (x >= xe[0]) & (x <= xe[-1]) &
               (y >= ye[0]) & (y <= ye[-1]))
    counts, _, _ = np.histogram2d(x[in_grid], y[in_grid], bins=(xe, ye))
    result = {
        "counts": counts.astype(int).tolist(),
        "included": int(in_grid.sum()),
        "excluded": int((~in_grid).sum()),
        "axis_order": "x_cell,y_cell",
    }
    if weights is not None:
        w = np.asarray(weights, dtype=float)
        if w.ndim != 1 or len(w) != len(x):
            raise ValueError("weights must be one-dimensional and match coordinate length")
        if not np.isfinite(w[in_grid]).all():
            raise ValueError("weights for included points must be finite")
        sums, _, _ = np.histogram2d(x[in_grid], y[in_grid], bins=(xe, ye), weights=w[in_grid])
        result["weighted_sums"] = sums.tolist()
    else:
        result["weighted_sums"] = None
    return result
