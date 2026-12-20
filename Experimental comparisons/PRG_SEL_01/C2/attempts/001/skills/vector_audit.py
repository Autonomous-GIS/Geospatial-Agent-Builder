"""Small, read-only GeoDataFrame profiling helper for vector-workflow pilots."""
from __future__ import annotations

import math


def audit_geodataframe(gdf, id_column=None):
    """Return JSON-friendly schema/geometry health metrics; never changes ``gdf``.

    Requires a GeoPandas GeoDataFrame. ``invalid_geometries`` excludes missing
    and empty values so those categories remain separately interpretable.
    """
    if not hasattr(gdf, "geometry") or gdf.geometry is None:
        raise ValueError("GeoDataFrame must have an active geometry column")
    geom = gdf.geometry
    missing = geom.isna()
    empty = (~missing) & geom.is_empty
    invalid = (~missing) & (~empty) & (~geom.is_valid)
    bounds = [float(x) for x in gdf.total_bounds]
    bounds = bounds if all(math.isfinite(x) for x in bounds) else None
    types = geom.geom_type
    type_counts = {}
    for name, count in types[~missing & ~empty].value_counts().items():
        type_counts[str(name)] = int(count)
    result = {
        "feature_count": int(len(gdf)),
        "crs": None if gdf.crs is None else gdf.crs.to_string(),
        "geometry_column": str(gdf.geometry.name),
        "geometry_types": dict(sorted(type_counts.items())),
        "missing_geometries": int(missing.sum()),
        "empty_geometries": int(empty.sum()),
        "invalid_geometries": int(invalid.sum()),
        "bounds": bounds,
        "columns": [str(c) for c in gdf.columns],
    }
    if id_column is not None:
        if id_column not in gdf.columns:
            raise ValueError(f"ID column not found: {id_column}")
        ids = gdf[id_column]
        result["id_column"] = str(id_column)
        result["missing_ids"] = int(ids.isna().sum())
        result["duplicate_nonnull_ids"] = int(ids[ids.notna()].duplicated().sum())
    return result


def audit_wkt_records(records, id_column=None, geometry_column="geometry_wkt", crs=None):
    """JSON-friendly test/pilot adapter; ``records`` contain WKT under geometry_column."""
    import geopandas as gpd
    import pandas as pd
    import shapely

    if not records:
        attrs = pd.DataFrame(columns=[] if id_column is None else [id_column])
        geometry = gpd.GeoSeries([], crs=crs, name="geometry")
        frame = gpd.GeoDataFrame(attrs, geometry=geometry, crs=crs)
    else:
        if any(geometry_column not in row for row in records):
            raise ValueError(f"Each record must include geometry column: {geometry_column}")
        frame = pd.DataFrame(records)
        geoms = shapely.from_wkt(frame.pop(geometry_column).tolist())
        frame = gpd.GeoDataFrame(frame, geometry=geoms, crs=crs)
    return audit_geodataframe(frame, id_column=id_column)
