"""Minimal grid-equivalence checker; not a semantic compatibility test.

Input mappings need crs, transform (six Affine coefficients), width and height.
CRS inputs should be normalized with rasterio.crs.CRS.from_user_input when
string aliases or WKT/EPSG equivalence must be recognized.
"""
from math import isclose, isfinite


def assess_grid(a, b, atol=0.0):
    """Compare CRS, shape, and all affine coefficients.

    ``atol`` is an explicit absolute tolerance in CRS coordinate units; no
    relative tolerance is used. Missing/invalid metadata yields a failed check.
    Returns JSON-friendly booleans and diagnostic reasons.
    """
    if not isinstance(atol, (int, float)) or not isfinite(atol) or atol < 0:
        return {
            "compatible_grid": False,
            "checks": {"crs": False, "shape": False, "transform": False},
            "reasons": ["invalid tolerance: expected a finite non-negative number"],
            "valid_input": False,
        }
    checks = {"crs": False, "shape": False, "transform": False}
    reasons = []
    try:
        ca, cb = a["crs"], b["crs"]
        checks["crs"] = ca is not None and cb is not None and ca == cb
    except (KeyError, TypeError):
        reasons.append("CRS missing")
    if not checks["crs"] and "CRS missing" not in reasons:
        reasons.append("CRS missing or unequal")
    try:
        shape_a = (a["height"], a["width"])
        shape_b = (b["height"], b["width"])
        checks["shape"] = all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in shape_a + shape_b) and shape_a == shape_b
    except (KeyError, TypeError):
        reasons.append("dimensions missing or invalid")
    if not checks["shape"] and "dimensions missing or invalid" not in reasons:
        reasons.append("dimensions unequal or invalid")
    try:
        ta, tb = tuple(a["transform"]), tuple(b["transform"])
        if len(ta) == 9 and len(tb) == 9:
            ta, tb = ta[:6], tb[:6]
        if len(ta) == 6 and len(tb) == 6:
            vals = tuple(float(x) for x in ta + tb)
            checks["transform"] = all(isfinite(x) for x in vals) and all(
                isclose(float(x), float(y), rel_tol=0.0, abs_tol=atol)
                for x, y in zip(ta, tb)
            )
    except (KeyError, TypeError, ValueError, OverflowError):
        pass
    if not checks["transform"]:
        reasons.append("transform missing, invalid, or unequal")
    return {"compatible_grid": all(checks.values()), "checks": checks, "reasons": reasons, "valid_input": True}
