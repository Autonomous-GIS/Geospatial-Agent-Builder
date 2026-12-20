"""Small guarded helper for planar line lengths; see SKILL.md for CRS selection."""
import pandas as pd
import geopandas as gpd
from shapely import from_wkt


def planar_length_m(geodataframe):
    """Return per-row planar line lengths in metres for an already projected GDF.

    Missing and empty geometries become NaN; non-line geometries raise. This
    verifies CRS metadata and units only, not whether the CRS is appropriate.
    """
    crs = geodataframe.crs
    if crs is None:
        raise ValueError("source/measurement CRS is required")
    if not crs.is_projected:
        raise ValueError("planar length requires a projected CRS, not degrees")
    axes = crs.axis_info
    if not axes or not axes[0].unit_conversion_factor:
        raise ValueError("cannot determine CRS linear-unit conversion to metres")
    factor = axes[0].unit_conversion_factor
    values = []
    for geom in geodataframe.geometry:
        if geom is None or geom.is_empty:
            values.append(float("nan"))
        elif geom.geom_type not in ("LineString", "MultiLineString"):
            raise TypeError(f"expected line geometry, got {geom.geom_type}")
        else:
            values.append(float(geom.length) * factor)
    return pd.Series(values, index=geodataframe.index, name="length_m", dtype="float64")


def sum_by(gdf, group_columns, length_column="length_m"):
    """Sum an existing per-feature length column, retaining null group keys."""
    return gdf.groupby(group_columns, dropna=False)[length_column].sum(min_count=1)


def planar_lengths_wkt(crs, wkts):
    """Convenience wrapper accepting WKT strings (None means missing)."""
    geoms = [None if wkt is None else from_wkt(wkt) for wkt in wkts]
    gdf = gpd.GeoDataFrame(geometry=geoms, crs=crs)
    result = planar_length_m(gdf)
    return [None if pd.isna(v) else float(v) for v in result]


def checked_planar_lengths_wkt(crs, wkts):
    """Return lengths or an explicit exception type for small validation runs."""
    try:
        return planar_lengths_wkt(crs, wkts)
    except (ValueError, TypeError) as exc:
        return {"error": type(exc).__name__}
