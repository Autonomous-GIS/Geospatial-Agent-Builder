import os, pandas as pd, geopandas as gpd, json, hashlib, importlib.metadata
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); d=pd.read_csv(ws/'fl_county_poverty.csv',dtype={'GEOID':'string'}); g=gpd.read_file(ws/'fl_county_poverty.gpkg',layer='fl_county_poverty')
print('csv rows',len(d),'columns',list(d.columns),'unique ids',d.GEOID.nunique(),'id sample',d.GEOID.head(3).tolist())
print('sum totals',d[['total_population_est','poverty_universe_est','below_poverty_est']].sum().to_dict())
print('poverty rate min/max',d.poverty_rate_pct.min(),d.poverty_rate_pct.max(),'null rate',d.poverty_rate_pct.isna().sum(),'tract total',d.n_tracts.sum())
print('gpkg',len(g),g.crs,g.geom_type.value_counts().to_dict(),'valid',g.geometry.is_valid.all(),'empty',g.geometry.is_empty.sum(),'bounds',g.total_bounds)
print('sample rows',d.head(3).to_string(index=False))
print('versions', {x:importlib.metadata.version(x) for x in ['pandas','geopandas','shapely','pyogrio'] if importlib.util.find_spec(x)})
for fn in ['acs_fl.csv','counties.geojson']:
 h=hashlib.sha256((Path(os.environ['AGENT_DATA_DIR'])/fn).read_bytes()).hexdigest()
 print(fn,h)
