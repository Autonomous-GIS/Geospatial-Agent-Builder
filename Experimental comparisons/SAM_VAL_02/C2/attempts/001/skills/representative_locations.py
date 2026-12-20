"""Small Shapely helper for polygon representative locations (Shapely >= 2.1 for pole)."""
import shapely
from shapely import Point
from shapely.geometry.base import BaseGeometry


def representative_location(geom: BaseGeometry, method: str = "interior", *, tolerance=None):
    """Return a Point or None for missing/empty geometry.

    Methods: centroid, interior (point_on_surface), pole (maximum inscribed circle center).
    Invalid/non-polygon input raises ValueError; repair/CRS decisions are intentionally explicit.
    """
    if geom is None or geom.is_empty:
        return None
    if geom.geom_type not in ("Polygon", "MultiPolygon"):
        raise ValueError(f"expected Polygon/MultiPolygon, got {geom.geom_type}")
    if not geom.is_valid:
        raise ValueError("invalid polygon; inspect and explicitly repair before use")
    if method == "centroid":
        return shapely.centroid(geom)
    if method == "interior":
        return shapely.point_on_surface(geom)
    if method == "pole":
        if not hasattr(shapely, "maximum_inscribed_circle"):
            raise RuntimeError("pole method requires Shapely >= 2.1")
        mic = shapely.maximum_inscribed_circle(geom, tolerance=tolerance)
        return Point(mic.coords[0])
    raise ValueError("method must be 'centroid', 'interior', or 'pole'")


def check_location_wkt(wkt: str, method: str = "interior", *, tolerance=None):
    """Test helper: return invariant diagnostics for a WKT polygon input."""
    from shapely import from_wkt
    geom = from_wkt(wkt)
    point = representative_location(geom, method, tolerance=tolerance)
    if point is None:
        return {"is_point": False, "covered": False, "is_empty": True}
    return {"is_point": point.geom_type == "Point", "covered": geom.covers(point), "is_empty": point.is_empty}


def rejects_invalid_wkt(wkt: str) -> bool:
    """Test helper confirming invalid polygons are rejected, not repaired silently."""
    from shapely import from_wkt
    try:
        representative_location(from_wkt(wkt))
    except ValueError:
        return True
    return False
