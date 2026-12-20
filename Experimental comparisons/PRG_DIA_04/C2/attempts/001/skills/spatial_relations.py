"""Small Shapely helper for explicit point/polygon boundary handling."""
from shapely import from_wkt
from shapely.geometry import Point, Polygon, MultiPolygon


def classify_point_in_polygon(point_wkt, polygon_wkt):
    """Classify one WKT point/polygon pair as inside, boundary, or outside.

    Returns missing if either WKT input is None and empty for an empty geometry.
    Invalid WKT, invalid non-empty geometry, or incompatible types raise ValueError.
    This does not resolve multiple polygon matches or apply a boundary policy.
    """
    if point_wkt is None or polygon_wkt is None:
        return "missing"
    try:
        point = from_wkt(point_wkt)
        polygon = from_wkt(polygon_wkt)
    except Exception as exc:
        raise ValueError("inputs must be valid WKT strings or None") from exc
    if not isinstance(point, Point) or not isinstance(polygon, (Polygon, MultiPolygon)):
        raise ValueError("expected WKT for a Point and Polygon or MultiPolygon")
    if point.is_empty or polygon.is_empty:
        return "empty"
    if not point.is_valid or not polygon.is_valid:
        raise ValueError("repair or explicitly handle invalid geometry before classification")
    if polygon.contains(point):
        return "inside"
    if polygon.covers(point):
        return "boundary"
    return "outside"
