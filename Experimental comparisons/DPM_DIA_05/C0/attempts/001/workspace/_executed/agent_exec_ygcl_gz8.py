import geopandas as gpd, fiona, pandas as pd, os, numpy as np
from shapely.geometry import shape
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(ws+'/roads_reviewed.gpkg',layer='roads_reviewed')
with fiona.open(data+'/counties.geojson') as src: b=shape(next(f['geometry'] for f in src if f['properties']['GEOID']=='53033'))
bm=gpd.GeoSeries([b],crs=4326).to_crs(32610).iloc[0]; gm=g.to_crs(32610)
print('count',len(g),'unique source_row',g.source_row.nunique(),'invalid',(~g.geometry.is_valid).sum(),'outside rows',(~gm.geometry.covered_by(bm)).sum())
print('length stored diff m',abs(gm.length.sum()-g.clip_length_m.sum()),'flagged dup rows',g.exact_clip_dup.sum(),'source duplicates',g.source_exact_dup.sum())
print('audit rows',len(pd.read_csv(ws+'/audit.csv')),'note words',len(open(ws+'/decision_note.md').read().split()))
print('artifacts',[(f,os.path.getsize(ws+'/'+f)) for f in ['roads_reviewed.gpkg','audit.csv','decision_note.md','analysis.py']])