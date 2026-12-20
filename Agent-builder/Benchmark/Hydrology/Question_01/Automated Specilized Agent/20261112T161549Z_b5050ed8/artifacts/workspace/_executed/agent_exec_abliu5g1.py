import os, json, geopandas as gpd, pandas as pd, rasterio
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['conestoga_hydrologic_units_assessment.png','conestoga_wbd_upstream_units.csv','conestoga_wbd_upstream_units.gpkg','skill_task_state.json']:
 p=W/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
if (W/'conestoga_wbd_upstream_units.gpkg').exists():
 import fiona
 print('gpkg layers',fiona.listlayers(W/'conestoga_wbd_upstream_units.gpkg'))
 for l in fiona.listlayers(W/'conestoga_wbd_upstream_units.gpkg'):
  x=gpd.read_file(W/'conestoga_wbd_upstream_units.gpkg',layer=l)
  print(l,len(x),x.crs, list(x.columns))
csv=pd.read_csv(W/'conestoga_wbd_upstream_units.csv')
print('csv n',len(csv),'area sum',csv.areasqkm.sum(),'huc12 count unique',csv.huc12.nunique())
g=gpd.read_file(D/'H02_regional.gpkg'); h=g[g.huc12.notna()]
sel=h[h.huc12.isin(csv.huc12)]
print('source-to-artifact ids same',set(sel.huc12)==set(csv.huc12),'area source sum',sel.areasqkm.sum())
print('attribute source',g.sourcedatadesc.dropna().unique()[:5], 'originator',g.sourceoriginator.dropna().unique()[:5], 'loaddate unique',g.loaddate.dropna().unique()[:8])
