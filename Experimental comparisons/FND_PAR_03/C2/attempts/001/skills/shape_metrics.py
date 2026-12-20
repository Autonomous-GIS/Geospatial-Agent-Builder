"""Planar polygon descriptors; use an appropriate projected CRS first."""
import math

def polygon_shape_metrics(geom):
    """Return planar descriptors for a valid Polygon or MultiPolygon.

    Values inherit the geometry coordinate units. Undefined ratios are None.
    This helper deliberately neither repairs geometry nor infers CRS suitability.
    """
    if isinstance(geom, str):
        from shapely import wkt
        geom = wkt.loads(geom)
    if geom is None or geom.is_empty:
        raise ValueError("geometry is missing or empty")
    if geom.geom_type not in ("Polygon", "MultiPolygon"):
        raise TypeError(f"expected Polygon/MultiPolygon, got {geom.geom_type}")
    if not geom.is_valid:
        raise ValueError("geometry is invalid; inspect and handle explicitly")
    area, perimeter = float(geom.area), float(geom.length)
    hull_area = float(geom.convex_hull.area)
    rect = geom.minimum_rotated_rectangle
    rect_area = float(rect.area)
    out = {
        "area": area, "perimeter": perimeter,
        "perimeter_area_ratio": perimeter / area if area > 0 else None,
        "square_shape_index": perimeter / (4 * math.sqrt(area)) if area > 0 else None,
        "circular_compactness": 4 * math.pi * area / perimeter**2 if perimeter > 0 else None,
        "solidity": area / hull_area if hull_area > 0 else None,
        "rectangularity": area / rect_area if rect_area > 0 else None,
        "elongation": None,
    }
    if rect.geom_type == "Polygon" and rect_area > 0:
        coords = list(rect.exterior.coords)
        sides = [math.hypot(coords[i+1][0]-coords[i][0], coords[i+1][1]-coords[i][1]) for i in range(4)]
        positive = [side for side in sides if side > 0]
        if len(positive) == 4:
            out["elongation"] = max(positive) / min(positive)
    return out
