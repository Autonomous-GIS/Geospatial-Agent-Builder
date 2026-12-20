import geopandas as gpd, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for f in root.glob('*.gpkg'):
 d=gpd.read_file(f)
 print(f.stem, d.shape, 'null share',d.age65_share_pct.isna().sum(),'geom invalid',(~d.geometry.is_valid).sum())
 print(d[['boroname','ntaname','age65_share_pct','total_population_estimate','age65_count_estimate','geography_support']].head(3).to_string(index=False))
 print('range',d.age65_share_pct.min(),d.age65_share_pct.max(),'mean',d.age65_share_pct.mean())
try:
 import libpysal, esda
 print('libpysal',libpysal.__version__,'esda',esda.__version__)
except Exception as e: print('spatial libs unavailable',repr(e))