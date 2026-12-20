"""Small GeoPandas helper for point-on-surface or planar centroid outputs."""
import geopandas as gpd


def polygon_location_layer(gdf, method="point_on_surface"):
    """Return an attribute-preserving point layer, null for unusable/non-polygons.

    For centroid, caller is responsible for choosing an appropriate projected CRS.
    This function deliberately does not repair or reproject input geometries.
    """
    if method not in {"point_on_surface", "centroid"}:
        raise ValueError("method must be 'point_on_surface' or 'centroid'")
    geom = gdf.geometry
    usable = ~geom.isna() & ~geom.is_empty & geom.is_valid & geom.geom_type.isin(["Polygon", "MultiPolygon"])
    points = [
        (polygon.representative_point() if method == "point_on_surface" else polygon.centroid) if ok else None
        for polygon, ok in zip(geom, usable)
    ]
    point_series = gpd.GeoSeries(points, index=gdf.index, crs=gdf.crs, name="geometry")
    attrs = gdf.drop(columns=gdf.geometry.name).copy()
    return gpd.GeoDataFrame(attrs, geometry=point_series, crs=gdf.crs)


def fixture_results():
    """Deterministic edge-case diagnostics used by the self-authored checks."""
    from shapely import wkt
    geoms = [
        wkt.loads("POLYGON ((0 0, 6 0, 6 6, 4 6, 4 2, 2 2, 2 6, 0 6, 0 0))"),
        wkt.loads("POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0), (4 4, 6 4, 6 6, 4 6, 4 4))"),
        wkt.loads("MULTIPOLYGON (((20 0, 22 0, 22 2, 20 2, 20 0)), ((30 0, 31 0, 31 1, 30 1, 30 0)))"),
        wkt.loads("POLYGON EMPTY"), None,
        wkt.loads("POLYGON ((0 0, 2 2, 0 2, 2 0, 0 0))"),
        wkt.loads("POINT (1 1)"),
    ]
    idx = [5, 5, 8, 9, 10, 11, 12]
    src = gpd.GeoDataFrame({"key": list("abcdefg"), "value": list(range(7))}, index=idx,
                           geometry=gpd.GeoSeries(geoms, index=idx, crs="EPSG:3857"))
    rp = polygon_location_layer(src)
    cent = polygon_location_layer(src, "centroid")
    return {
        "rows": len(rp), "keys": rp["key"].tolist(), "indices": rp.index.tolist(),
        "usable_types": [str(x.geom_type) if x is not None else None for x in rp.geometry],
        "interior_valid": [bool(poly.covers(point)) if poly is not None and not poly.is_empty and poly.is_valid and poly.geom_type in ("Polygon", "MultiPolygon") else point is None
                            for poly, point in zip(src.geometry, rp.geometry)],
        "concave_centroid_inside": bool(src.geometry.iloc[0].covers(cent.geometry.iloc[0])),
        "donut_centroid_in_hole": bool(src.geometry.iloc[1].contains(cent.geometry.iloc[1])) is False,
        "crs": rp.crs.to_epsg(), "attributes_preserved": rp["value"].tolist() == list(range(7)),
    }
