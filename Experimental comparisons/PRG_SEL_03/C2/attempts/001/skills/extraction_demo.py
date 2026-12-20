import geopandas as gpd
from shapely import from_wkt

def run_case(mode, source_wkt, aoi_wkt, predicate="intersects"):
    """Tiny deterministic demo of whole-feature selection versus clip/overlay."""
    source = from_wkt(source_wkt)
    aoi_geom = from_wkt(aoi_wkt)
    left = gpd.GeoDataFrame({"source_id": [0]}, geometry=[source], crs="EPSG:3857")
    right = gpd.GeoDataFrame({"aoi_id": [0]}, geometry=[aoi_geom], crs="EPSG:3857")
    if mode == "select":
        joined = gpd.sjoin(left, right, how="inner", predicate=predicate)
        out = left.loc[left.source_id.isin(joined.source_id.unique())].copy()
    elif mode == "clip":
        out = gpd.clip(left, right, keep_geom_type=False)
    elif mode == "overlay":
        out = gpd.overlay(left, right, how="intersection", keep_geom_type=False)
    else:
        raise ValueError("mode must be select, clip, or overlay")
    return {
        "count": int(len(out)),
        "types": sorted(out.geometry.geom_type.tolist()),
        "wkt": out.geometry.to_wkt(rounding_precision=3).tolist(),
        "lengths": [round(float(x), 3) for x in out.geometry.length],
        "areas": [round(float(x), 3) for x in out.geometry.area],
    }
