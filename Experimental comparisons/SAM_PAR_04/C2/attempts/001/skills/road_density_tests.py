"""Self-authored synthetic tests; expected values follow Euclidean geometry."""
import geopandas as gpd
from shapely.geometry import LineString, Polygon
from road_density import road_density_by_zone


def crossing_zones():
    zones = gpd.GeoDataFrame({"zone_id": ["a", "b"], "geometry": [
        Polygon([(0, 0), (10, 0), (10, 10), (0, 10)]),
        Polygon([(10, 0), (20, 0), (20, 10), (10, 10)]),
    ]}, crs="EPSG:3857")
    roads = gpd.GeoDataFrame({"geometry": [LineString([(-5, 5), (25, 5)])]}, crs="EPSG:3857")
    return roads, zones


def crossing():
    roads, zones = crossing_zones()
    out = road_density_by_zone(roads, zones)
    return {"lengths": out["road_length_m"].tolist(),
            "areas": out["area_m2"].tolist(),
            "densities": out["road_density_km_per_km2"].tolist()}


def no_roads():
    _, zones = crossing_zones()
    roads = gpd.GeoDataFrame({"geometry": []}, geometry="geometry", crs="EPSG:3857")
    out = road_density_by_zone(roads, zones)
    return out["road_length_m"].tolist()


def rejects_geographic_crs():
    roads, zones = crossing_zones()
    roads = roads.set_crs("EPSG:4326", allow_override=True)
    zones = zones.set_crs("EPSG:4326", allow_override=True)
    try:
        road_density_by_zone(roads, zones)
    except ValueError as e:
        return str(e)
    raise AssertionError("geographic CRS should be rejected")


def rejects_duplicate_zone_ids():
    roads, zones = crossing_zones()
    zones.loc[1, "zone_id"] = "a"
    try:
        road_density_by_zone(roads, zones)
    except ValueError as e:
        return str(e)
    raise AssertionError("duplicate zone IDs should be rejected")
