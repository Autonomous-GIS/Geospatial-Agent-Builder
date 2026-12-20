from pathlib import Path
import os
p=Path(os.environ['AGENT_WORKSPACE'])/'analysis.py';s=p.read_text()
s=s.replace('    roads = roads.drop_duplicates("_geom_key", keep="first").drop(columns="_geom_key").reset_index(drop=True)\n    roads_proj', '    roads = roads.drop_duplicates("_geom_key", keep="first").drop(columns="_geom_key").reset_index(drop=True)\n    unique_road_geometries = bool(roads.geometry.map(lambda g: shapely.normalize(g).wkb).is_unique)\n    if not unique_road_geometries: raise ValueError("Road geometry de-duplication failed")\n    roads_proj')
s=s.replace('        "both_target_counties_present": True,','        "both_target_counties_present": True,\n        "road_geometry_unique_after_dedup": unique_road_geometries,')
p.write_text(s)
# align note exact example numbers
p=w=Path(os.environ['AGENT_WORKSPACE'])/'decision_note.md'; s=p.read_text().replace('327.06 (24.28 km)','327.06 (24.29 km)').replace('701 (33.53 km)','701 (33.54 km)').replace('730.06 (26.29 km)','730.06 (26.30 km)');p.write_text(s)
