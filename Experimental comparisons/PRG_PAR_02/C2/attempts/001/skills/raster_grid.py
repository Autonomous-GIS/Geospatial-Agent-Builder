"""Small Rasterio helper for strict same-grid checks (not accuracy checks)."""
from math import isfinite
from rasterio.crs import CRS


def same_grid(a, b, transform_atol=1e-9):
    """Return whether metadata dicts describe the same pixel grid.

    Required keys: crs (Rasterio CRS or user-input string), transform (six
    Affine coefficients in Rasterio order: a,b,c,d,e,f), width, height.
    The tolerance is absolute in map units and applies only to transform
    coefficients; choose it for the CRS/coordinate magnitude. Missing or
    invalid metadata returns False. This says nothing about source accuracy,
    masks, or scientific equivalence.
    """
    try:
        if transform_atol < 0 or not isfinite(float(transform_atol)):
            return False
        if a["crs"] is None or b["crs"] is None:
            return False
        if CRS.from_user_input(a["crs"]) != CRS.from_user_input(b["crs"]):
            return False
        if int(a["width"]) <= 0 or int(a["height"]) <= 0:
            return False
        if int(a["width"]) != int(b["width"]) or int(a["height"]) != int(b["height"]):
            return False
        ta, tb = tuple(a["transform"]), tuple(b["transform"])
        if len(ta) < 6 or len(tb) < 6:
            return False
        ta, tb = ta[:6], tb[:6]
        if not all(isfinite(float(x)) for x in ta + tb):
            return False
        return all(abs(float(x) - float(y)) <= transform_atol for x, y in zip(ta, tb))
    except (KeyError, TypeError, ValueError, OverflowError):
        return False
