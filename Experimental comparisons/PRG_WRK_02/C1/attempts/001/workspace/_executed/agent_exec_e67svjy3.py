from pathlib import Path
import os,json,csv
ws=Path(os.environ['AGENT_WORKSPACE'])
print((ws/'travis_terrain_cover.csv').read_text())
m=json.loads((ws/'grid_metadata.json').read_text())
print({k:m[k] for k in ['target_crs','width','height','bounds','valid_landcover_pixels','pixels_with_slope_and_cover','landcover_class_pixel_counts','elevation_unit_metadata','elevation_vertical_units_assumption']})
print('files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file() and p.name in ['terrain_cover_pipeline.py','travis_terrain_cover.csv','grid_metadata.json','test_terrain_cover_pipeline.py']])