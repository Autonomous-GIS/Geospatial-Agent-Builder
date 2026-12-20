import geopandas as gpd
import pandas as pd
from pyproj import CRS


def road_length_density(roads, areas, area_id, target_crs):
    """Planar km of clipped linework per km² of polygon, in target_crs.

    Preconditions: input CRS metadata are correct; target_crs is an appropriate
    projected CRS; roads have already been filtered/deduplicated as intended.
    Overlapping polygons intentionally count a road in each intersected unit.
    """
    if roads.crs is None or areas.crs is None:
        raise ValueError("Both inputs must have a known CRS")
    if area_id not in areas.columns:
        raise KeyError(f"Missing area ID field: {area_id}")
    if areas[area_id].isna().any() or areas[area_id].duplicated().any():
        raise ValueError("Area IDs must be non-null and unique")
    if areas.empty:
        raise ValueError("No analysis polygons supplied")

    crs = CRS.from_user_input(target_crs)
    if not crs.is_projected:
        raise ValueError("Planar workflow requires a projected target CRS")
    axes = crs.axis_info
    if len(axes) < 2 or axes[0].unit_conversion_factor is None:
        raise ValueError("Cannot determine target CRS linear units")
    m_per_unit = float(axes[0].unit_conversion_factor)
    if axes[1].unit_conversion_factor is None or abs(
        float(axes[1].unit_conversion_factor) - m_per_unit
    ) > 1e-12:
        raise ValueError("Target CRS horizontal axes must use matching units")

    a = areas.to_crs(crs).copy()
    r = roads.to_crs(crs)[[roads.geometry.name]].copy()
    if not a.geometry.is_valid.all() or a.geometry.is_empty.any() or a.geometry.isna().any():
        raise ValueError("Analysis polygons must be non-empty and valid")
    if not a.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Analysis units must be Polygon or MultiPolygon")
    if a.geometry.area.le(0).any():
        raise ValueError("Analysis polygons must have positive area")
    if not r.empty:
        if r.geometry.isna().any() or r.geometry.is_empty.any() or not r.geometry.is_valid.all():
            raise ValueError("Road geometries must be non-empty and valid")
        if not r.geom_type.isin(["LineString", "MultiLineString"]).all():
            raise ValueError("Road features must be LineString or MultiLineString")

    a["area_km2"] = a.geometry.area * (m_per_unit ** 2) / 1_000_000
    if r.empty:
        a["road_km"] = 0.0
    else:
        # Roads first: keep line output and discard point-only touches.
        pieces = gpd.overlay(r, a[[area_id, a.geometry.name]],
                             how="intersection", keep_geom_type=True)
        pieces["_length_km"] = pieces.geometry.length * m_per_unit / 1_000
        totals = pieces.groupby(area_id)["_length_km"].sum()
        a["road_km"] = a[area_id].map(totals).fillna(0.0)
    a["density_km_per_km2"] = a["road_km"] / a["area_km2"]
    return a


def density_case(area_features, road_features, target_crs,
                 area_source_crs=None, road_source_crs=None):
    """JSON-friendly adapter for small deterministic synthetic tests.

    Area features are {"id": value, "coordinates": [[x, y], ...]}; road
    features are {"coordinates": [[x, y], ...]}. This is a test aid, not a
    general GIS file reader. Output values are rounded to 9 decimal places.
    """
    from shapely.geometry import Polygon, LineString

    area_crs = area_source_crs or target_crs
    road_crs = road_source_crs or target_crs
    areas = gpd.GeoDataFrame(
        {"unit_id": [f["id"] for f in area_features],
         "geometry": [Polygon(f["coordinates"]) for f in area_features]},
        geometry="geometry", crs=area_crs)
    roads = gpd.GeoDataFrame(
        {"geometry": [LineString(f["coordinates"]) for f in road_features]},
        geometry="geometry", crs=road_crs)
    result = road_length_density(roads, areas, "unit_id", target_crs)
    fields = ["unit_id", "area_km2", "road_km", "density_km_per_km2"]
    return [
        {"unit_id": row["unit_id"],
         "area_km2": round(float(row["area_km2"]), 9),
         "road_km": round(float(row["road_km"]), 9),
         "density_km_per_km2": round(float(row["density_km_per_km2"]), 9)}
        for _, row in result[fields].iterrows()
    ]


def density_error_case(area_features, road_features, target_crs,
                       area_source_crs=None, road_source_crs=None):
    """Capture validation failure for synthetic test cases only."""
    try:
        density_case(area_features, road_features, target_crs,
                     area_source_crs=area_source_crs,
                     road_source_crs=road_source_crs)
    except Exception as exc:
        return {"exception": type(exc).__name__, "message": str(exc)}
    return {"exception": None, "message": None}
