"""Small array-level examples; this does not read or georeference rasters."""
import numpy as np

def add_with_validity(a, b, valid_a, valid_b, fill=-9999.0):
    """Add same-shaped arrays; only cells valid in both finite inputs are valid.

    Returns (values, valid_mask) as nested lists. `fill` is stored outside
    valid cells; caller must choose an output dtype and unambiguous nodata
    encoding when writing a real raster.
    """
    arrays = [np.asarray(x) for x in (a, b, valid_a, valid_b)]
    if any(x.shape != arrays[0].shape for x in arrays[1:]):
        raise ValueError("inputs and validity masks must have identical shapes")
    aa, bb = arrays[0].astype(np.float64), arrays[1].astype(np.float64)
    valid = arrays[2].astype(bool) & arrays[3].astype(bool)
    valid &= np.isfinite(aa) & np.isfinite(bb)
    out = np.full(aa.shape, fill, dtype=np.float64)
    out[valid] = aa[valid] + bb[valid]
    return out.tolist(), valid.tolist()
