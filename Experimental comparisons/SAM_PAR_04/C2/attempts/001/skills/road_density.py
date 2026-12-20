"""Small tested helper for vector road-length density in metric projected CRS."""
import geopandas as gpd


def road_density_by_zone(roads, zones, zone_id="zone_id"):
    """Return copy of polygon zones with clipped road length and km/km^2 density.

    Inputs must be GeoDataFrames in the same projected CRS with metre units.
    Roads should already have objective-appropriate class/deduplication filters.
    Overlapping zones are calculated independently; boundary allocation follows
    geometric intersection, so a line on a shared boundary may be counted twice.
    """
    if roads.crs is None or zones.crs is None:
        raise ValueError("Both layers must have a defined CRS")
    if roads.crs != zones.crs:
        raise ValueError("Reproject both layers to the same CRS first")
    crs = zones.crs
    if not crs.is_projected:
        raise ValueError("Use a suitable projected CRS")
    if not crs.axis_info or any(abs(ax.unit_conversion_factor - 1.0) > 1e-9 for ax in crs.axis_info[:2]):
        raise ValueError("Projected CRS must use metres on its first two axes")
    if zone_id not in zones.columns or zones[zone_id].isna().any() or zones[zone_id].duplicated().any():
        raise ValueError("zone_id must exist, be non-null, and be unique")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Road geometries may not be null or empty")
    if zones.geometry.isna().any() or zones.geometry.is_empty.any():
        raise ValueError("Zone geometries may not be null or empty")
    if not roads.geometry.geom_type.isin(["LineString", "MultiLineString"]).all():
        raise ValueError("Road inputs must be LineString or MultiLineString")
    if not zones.geometry.geom_type.isin(["Polygon", "MultiPolygon"]).all():
        raise ValueError("Zone inputs must be Polygon or MultiPolygon")
    if not roads.geometry.is_valid.all() or not zones.geometry.is_valid.all():
        raise ValueError("Repair invalid geometry explicitly before measuring")
    if (zones.geometry.area <= 0).any():
        raise ValueError("Zone area must be positive")

    lengths = {}
    if len(roads):
        parts = gpd.overlay(roads[[roads.geometry.name]], zones[[zone_id, zones.geometry.name]],
                            how="intersection", keep_geom_type=True)
        if len(parts):
            parts = parts.loc[parts.geometry.geom_type.isin(["LineString", "MultiLineString"])]
            totals = parts.assign(_length_m=parts.geometry.length).groupby(zone_id)["_length_m"].sum()
            lengths = totals.to_dict()
    out = zones.copy()
    out["area_m2"] = out.geometry.area
    out["road_length_m"] = out[zone_id].map(lengths).fillna(0.0)
    out["road_density_km_per_km2"] = 1000.0 * out["road_length_m"] / out["area_m2"]
    return out
