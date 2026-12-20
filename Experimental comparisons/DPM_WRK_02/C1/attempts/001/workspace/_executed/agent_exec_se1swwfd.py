import geopandas as gpd, pandas as pd, os, numpy as np, shapely
w=os.environ['AGENT_WORKSPACE'];inp=os.environ['AGENT_DATA_DIR']
o=gpd.read_file(os.path.join(w,'maricopa_roads_by_tract.gpkg'),layer='roads_by_tract')
s=gpd.read_file(os.path.join(inp,'roads_az.gpkg'),layer='roads'); s=s[s.county_geoid.eq('04013')].copy();s['source_row_id']=s.index+1;s=s.to_crs(26912)
ss=s.set_index('source_row_id').geometry.length
oo=o.groupby('source_row_id').length_m.sum()
d=(oo-ss.reindex(oo.index));print('excess rows',int((d>0.01).sum()),'max excess',d.max(),'sum excess',d.clip(lower=0).sum(),'under sum',d.clip(upper=0).sum())
print(d.sort_values(ascending=False).head(10).to_string())
# Inspect tract polygon pair overlap candidates via intersections perhaps spatial pair overlap area
tr=gpd.read_file(os.path.join(inp,'tracts_az.gpkg'),layer='tracts');tr=tr[tr.GEOID.str.startswith('04013')].to_crs(26912)
# sample highest
for rid,ex in d.sort_values(ascending=False).head(3).items():
 print('rid',rid,'excess',ex,'len',ss.loc[rid], 'pieces',o[o.source_row_id==rid][['tract_geoid','length_m']].to_dict('records'))
