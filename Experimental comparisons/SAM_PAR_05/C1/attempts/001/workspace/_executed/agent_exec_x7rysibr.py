import os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'analysis.py')
s=open(p).read()
s=s.replace('import geopandas as gpd\nfrom scipy.stats', 'import geopandas as gpd\nimport shapely\nfrom scipy.stats')
s=s.replace('    roads = roads.to_crs(TARGET_CRS)\n    roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty &\n                      roads.geom_type.isin(["LineString", "MultiLineString"])].reset_index(drop=True)\n    road_geoms = roads.geometry.to_list()', '''    roads = roads.to_crs(TARGET_CRS)
    n_road_features_bbox = len(roads)
    invalid_roads = int((~roads.geometry.is_valid).sum())
    roads = roads.loc[roads.geometry.notna() & ~roads.geometry.is_empty &
                      roads.geom_type.isin(["LineString", "MultiLineString"])].reset_index(drop=True)
    # Exact coincident centerline geometries are redundant for a length-density measure.
    # Canonicalization also identifies reversed-coordinate copies; do not dissolve partial overlaps.
    geom_keys = roads.geometry.map(lambda g: shapely.to_wkb(shapely.normalize(g)))
    exact_duplicates_removed = int(geom_keys.duplicated().sum())
    roads = roads.loc[~geom_keys.duplicated()].reset_index(drop=True)
    road_geoms = roads.geometry.to_list()''')
s=s.replace('"nearby_road_features_used": int(len(roads)), "road_geometries_invalid_or_empty_removed": 0,', '"nearby_road_features_in_bbox_before_deduplication": int(n_road_features_bbox),\n        "nearby_unique_road_geometries_used": int(len(roads)),\n        "exact_coincident_road_geometries_removed": int(exact_duplicates_removed),\n        "invalid_road_geometries_in_bbox": int(invalid_roads),')
s=s.replace('"road_features_duplicate_LINEARID_possible": int(roads["LINEARID"].duplicated().sum()) if "LINEARID" in roads else None,', '"duplicate_LINEARID_remaining_after_geometry_deduplication": int(roads["LINEARID"].duplicated().sum()) if "LINEARID" in roads else None,')
s=s.replace('"mapped centerline length per polygon area; external rings exclude focal tract"', '"unique mapped centerline geometry length per polygon area; exact coincident geometries removed; external rings exclude focal tract"')
open(p,'w').write(s)
print('modified')