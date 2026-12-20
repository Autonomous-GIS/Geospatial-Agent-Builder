"""Small, non-repairing geometry diagnostics for road QA."""
from shapely import wkt
from shapely.errors import GEOSException


def diagnose_wkt_geometries(values, expected_types=("LineString", "MultiLineString")):
    """Return row positions by issue for WKT strings/None; does not repair data.

    This is a lightweight QA helper, not a substitute for layer-level CRS,
    schema, topology, or semantic review. Length is in coordinate units.
    """
    issues = {name: [] for name in
              ("null", "parse_error", "empty", "wrong_type", "zero_length", "invalid_nonempty")}
    for i, value in enumerate(values):
        if value is None:
            issues["null"].append(i)
            continue
        try:
            geom = wkt.loads(value)
        except (TypeError, ValueError, GEOSException):
            issues["parse_error"].append(i)
            continue
        if geom is None:
            issues["null"].append(i)
            continue
        if geom.is_empty:
            issues["empty"].append(i)
            continue
        if geom.geom_type not in expected_types:
            issues["wrong_type"].append(i)
        if geom.geom_type in ("LineString", "MultiLineString") and geom.length == 0:
            issues["zero_length"].append(i)
        if not geom.is_valid:
            issues["invalid_nonempty"].append(i)
    return issues
