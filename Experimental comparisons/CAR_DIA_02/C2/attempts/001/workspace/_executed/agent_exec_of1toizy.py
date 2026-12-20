import pandas as pd, geopandas as gpd, numpy as np, pathlib, os
from PIL import Image
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(w/'tract_road_values.csv',dtype={'GEOID':str}); tr=gpd.read_file(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'")
assert len(d)==39 and d.GEOID.is_unique and set(d.GEOID)==set(tr.GEOID)
assert d.assigned_unique_geometry_count.notna().all() and d.road_length_km_per_land_km2.notna().all()
assert (d.road_length_km>0).all() and (d.land_area_km2>0).all()
print('density delta max',float((d.road_length_km/d.land_area_km2-d.road_length_km_per_land_km2).abs().max()))
print('rho CSV precision',d.road_length_km.corr(d.road_length_km_per_land_km2,method='spearman'))
print('quintile counts',d.density_quintile.value_counts().sort_index().to_dict(),d.total_length_quintile.value_counts().sort_index().to_dict())
print(pd.crosstab(d.density_quintile,d.total_length_quintile))
im=Image.open(w/'coconino_road_map.png'); print('png',im.size,im.mode,'csv rows',len(d),'review bytes',(w/'map_review.md').stat().st_size)
print('outputs',[(f,(w/f).stat().st_size) for f in ['coconino_road_map.png','tract_road_values.csv','map_review.md']])