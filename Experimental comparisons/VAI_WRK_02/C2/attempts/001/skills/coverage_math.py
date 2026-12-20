"""Small pure-NumPy helpers for explicit raster coverage counts."""
import numpy as np

def coverage_counts(aoi_cells, valid_cells):
    """Count AOI and valid cells from same-shaped boolean-like arrays.

    aoi_cells is the full denominator on a declared analysis grid; cells outside
    the raster footprint must be False in valid_cells. valid_cells should already
    encode the selected band's validity and any required data-quality exclusions.
    """
    aoi = np.asarray(aoi_cells, dtype=bool)
    valid = np.asarray(valid_cells, dtype=bool)
    if aoi.shape != valid.shape:
        raise ValueError("aoi_cells and valid_cells must have identical shapes")
    n_aoi = int(np.count_nonzero(aoi))
    n_valid = int(np.count_nonzero(aoi & valid))
    pct = (100.0 * n_valid / n_aoi) if n_aoi else None
    return {"aoi_cells": n_aoi, "valid_aoi_cells": n_valid, "invalid_aoi_cells": n_aoi-n_valid, "coverage_percent": pct}
