"""Small metadata preflight for cell-wise raster operations.

Inputs should be mappings with canonical CRS identifiers, width, height, and
a six- or nine-number affine transform (as Rasterio Affine tuple).
This does not reproject, compare pixel values, or validate nodata semantics.
"""
from math import isclose


def compare_raster_grids(left, right, *, transform_atol=0.0):
    """Return JSON-safe grid equality and reasons; canonicalize CRS beforehand."""
    if transform_atol < 0:
        raise ValueError("transform_atol must be non-negative")
    mismatches = []
    for key in ("crs", "width", "height"):
        if key not in left or key not in right:
            mismatches.append(f"missing {key}")
        elif left[key] != right[key]:
            mismatches.append(key)
    if "transform" not in left or "transform" not in right:
        mismatches.append("missing transform")
    else:
        a, b = tuple(left["transform"]), tuple(right["transform"])
        if len(a) not in (6, 9) or len(b) not in (6, 9):
            raise ValueError("transform must contain 6 or 9 values")
        # Affine tuple's first six coefficients define the 2-D pixel transform.
        if not all(isclose(float(x), float(y), rel_tol=0.0, abs_tol=transform_atol)
                   for x, y in zip(a[:6], b[:6])):
            mismatches.append("transform")
    return {"same_grid": not mismatches, "mismatches": mismatches}
