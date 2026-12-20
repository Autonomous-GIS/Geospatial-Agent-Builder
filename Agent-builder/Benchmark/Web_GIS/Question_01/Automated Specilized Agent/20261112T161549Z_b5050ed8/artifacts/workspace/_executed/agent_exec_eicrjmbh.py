import geopandas as gpd, os, json, zipfile
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
for fn in ['park_property_footprints_nyc.gpkg','schools_brooklyn.gpkg','nta_brooklyn.gpkg']:
 g=gpd.read_file(D/fn)
 print(fn, 'rows',len(g),'cols',list(g.columns))
 for c in [':created_at',':updated_at','created_at','updated_at','acquisitiondate']:
  if c in g:
   print(c,'range',str(g[c].min()),str(g[c].max()),'null',int(g[c].isna().sum()),'sample',g[c].head(3).tolist())
print('zip files',zipfile.ZipFile(W/'brooklyn_parks_public_schools_explorer.zip').namelist())
print('archive ok',zipfile.ZipFile(W/'brooklyn_parks_public_schools_explorer.zip').testzip())
print('artifacts', [(p.name,p.stat().st_size) for p in (W/'brooklyn_explorer').iterdir()])