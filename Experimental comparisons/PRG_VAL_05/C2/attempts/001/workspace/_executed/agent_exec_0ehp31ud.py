import os,sys
from pathlib import Path
import geopandas as gpd
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from analysis import aggregate_counties
inp=Path(os.environ['AGENT_DATA_DIR'])
r=gpd.read_file(inp/'roads_wa.gpkg',layer='roads')
r['_geomkey']=r.geometry.to_wkb()
dup=r[r._geomkey.duplicated(keep='first')].drop(columns='_geomkey').copy()
c=gpd.read_file(inp/'counties.geojson'); c=c[c.STATEFP.astype(str).str.zfill(2)=='53'].copy()
print('extra rows',len(dup))
df,check=aggregate_counties(dup,c)
print('within counties extra exact duplicate km',df.mapped_road_km.sum(),'union',check['union_clipped_total_km'],'rows positive',df.intersecting_road_feature_count.sum())