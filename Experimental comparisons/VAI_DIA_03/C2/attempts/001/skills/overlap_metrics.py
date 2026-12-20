"""Planar overlap diagnostics for a single polygon pair.

Inputs must already be valid polygonal geometries transformed to the same
appropriate projected CRS. This helper does not select a CRS or infer identity.
"""

def overlap_metrics(source, target):
    """Return intersection area, directional coverages, and IoU.

    Areas use the geometries' coordinate units squared. Caller is responsible
    for CRS suitability (typically a suitable projected/equal-area CRS).
    Raises ValueError for missing, empty, invalid, non-polygonal, or zero-area
    inputs rather than silently producing misleading ratios.
    """
    from shapely.geometry import Polygon, MultiPolygon
    from shapely import from_wkt

    if isinstance(source, str):
        source = from_wkt(source)
    if isinstance(target, str):
        target = from_wkt(target)
    allowed = (Polygon, MultiPolygon)
    for label, geom in (("source", source), ("target", target)):
        if geom is None or geom.is_empty:
            raise ValueError(f"{label} geometry is missing or empty")
        if not isinstance(geom, allowed):
            raise ValueError(f"{label} geometry must be Polygon or MultiPolygon")
        if not geom.is_valid:
            raise ValueError(f"{label} geometry is invalid")
    source_area = float(source.area)
    target_area = float(target.area)
    if source_area <= 0 or target_area <= 0:
        raise ValueError("input polygon areas must be positive")
    intersection_area = float(source.intersection(target).area)
    union_area = source_area + target_area - intersection_area
    if union_area <= 0:
        raise ValueError("polygon union area must be positive")
    return {
        "intersection_area": intersection_area,
        "source_coverage": intersection_area / source_area,
        "target_coverage": intersection_area / target_area,
        "iou": intersection_area / union_area,
    }
