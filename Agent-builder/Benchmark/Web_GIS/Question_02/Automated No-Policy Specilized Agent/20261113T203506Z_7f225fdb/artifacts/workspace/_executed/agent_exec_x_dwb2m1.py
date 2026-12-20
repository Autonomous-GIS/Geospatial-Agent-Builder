import geopandas as gpd, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['park_property_footprints_nyc.gpkg','nta_brooklyn.gpkg','schools_brooklyn.gpkg']:
 g=gpd.read_file(base/fn)
 cols=[c for c in [':created_at',':updated_at','acquisitiondate'] if c in g]
 print(fn, {c:{'null':int(g[c].isna().sum()),'unique':int(g[c].nunique(dropna=True)),'min':str(g[c].min()),'max':str(g[c].max())} for c in cols})
