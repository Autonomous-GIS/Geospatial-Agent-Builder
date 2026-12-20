"""Small CRS-explicit helpers for measured horizontal road-line lengths."""
from collections import Counter
from pyproj import CRS, Geod, Transformer
from shapely.ops import transform as transform_geometry
from shapely.geometry import shape


def measure_line_lengths(geometries, source_crs, *, method="projected", target_crs=None, ellipsoid=None):
    """Return per-input lengths in meters plus audit counts.

    Only LineString/MultiLineString geometries are measured. Missing, empty,
    invalid, and other geometry types yield None and are counted. No repair or
    deduplication is attempted. `projected` requires a projected target CRS;
    `geodesic` computes ellipsoidal length from the CRS's geodetic coordinates.
    """
    src = CRS.from_user_input(source_crs)  # raises if CRS is unknown/unparseable
    if method == "projected":
        if target_crs is None:
            raise ValueError("target_crs is required for projected measurements")
        target = CRS.from_user_input(target_crs)
        if not target.is_projected:
            raise ValueError("target_crs must be projected with linear units")
        if not target.axis_info or target.axis_info[0].unit_conversion_factor is None:
            raise ValueError("target CRS axis unit cannot be converted to meters")
        factor = float(target.axis_info[0].unit_conversion_factor)
        transformer = Transformer.from_crs(src, target, always_xy=True)
        project = lambda geom: transform_geometry(transformer.transform, geom)
        measure = lambda geom: project(geom).length * factor
    elif method == "geodesic":
        geo = src.geodetic_crs
        if geo is None:
            raise ValueError("source CRS has no geodetic CRS")
        transformer = Transformer.from_crs(src, geo, always_xy=True)
        project = lambda geom: transform_geometry(transformer.transform, geom)
        geod = Geod(ellps=ellipsoid) if ellipsoid else geo.get_geod()
        measure = lambda geom: geod.geometry_length(project(geom))
    else:
        raise ValueError("method must be 'projected' or 'geodesic'")

    lengths, counts = [], Counter()
    for geom in geometries:
        if isinstance(geom, dict):
            geom = shape(geom)
        if geom is None:
            status = "missing"
        elif geom.is_empty:
            status = "empty"
        elif geom.geom_type not in ("LineString", "MultiLineString"):
            status = "unsupported_type"
        elif not geom.is_valid:
            status = "invalid"
        else:
            status = "measured"
        counts[status] += 1
        lengths.append(measure(geom) if status == "measured" else None)
    return {"lengths_m": lengths, "counts": dict(counts)}
