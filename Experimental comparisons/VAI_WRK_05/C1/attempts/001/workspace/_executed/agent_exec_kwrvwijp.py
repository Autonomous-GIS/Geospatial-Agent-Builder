from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text()
s=s.replace('import geopandas as gpd\n','import geopandas as gpd\nimport shapely\n')
s=s.replace('''    roads = gpd.read_file(indir / "roads_wa.gpkg")
    if roads.crs is None: raise ValueError("Road CRS missing")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Null/empty road geometries need resolution")
    if not roads.geometry.is_valid.all(): raise ValueError("Invalid road geometry")
    roads_proj = roads.to_crs(ROAD_CRS)''','''    roads = gpd.read_file(indir / "roads_wa.gpkg")
    if roads.crs is None: raise ValueError("Road CRS missing")
    if roads.geometry.isna().any() or roads.geometry.is_empty.any():
        raise ValueError("Null/empty road geometries need resolution")
    if not roads.geometry.is_valid.all(): raise ValueError("Invalid road geometry")
    road_rows_source = len(roads)
    # The inventory repeats some identical physical lines (including across
    # county IDs). Deduplicate normalized geometry globally before clipping.
    roads["_geom_key"] = roads.geometry.map(lambda g: shapely.normalize(g).wkb)
    duplicate_geometry_rows = int(roads._geom_key.duplicated().sum())
    roads = roads.drop_duplicates("_geom_key", keep="first").drop(columns="_geom_key").reset_index(drop=True)
    roads_proj = roads.to_crs(ROAD_CRS)''')
s=s.replace('road_qa[crow.GEOID] = {"candidate_features": int(len(candidate)),','road_qa[crow.GEOID] = {"candidate_features_unique_geometry": int(len(candidate)),')
s=s.replace('qa = {"roads": road_qa, "tracts": {}, "hospital_records_open_national": open_count,','qa = {"roads": road_qa, "road_rows_source": road_rows_source,\n          "duplicate_geometries_removed": duplicate_geometry_rows,\n          "road_rows_after_geometry_dedup": int(len(roads)),\n          "tracts": {}, "hospital_records_open_national": open_count,')
p.write_text(s)
import subprocess,sys
q=subprocess.run([sys.executable,str(p)],capture_output=True,text=True,timeout=300);print(q.returncode,q.stdout[-1500:],q.stderr[-1000:])