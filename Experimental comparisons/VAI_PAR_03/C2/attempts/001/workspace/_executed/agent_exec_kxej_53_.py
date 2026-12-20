import os, pandas as pd, geopandas as gpd, numpy as np, pyproj, shapely, scipy
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']);
h=pd.read_csv(r/'hospitals.csv', dtype={'hospital_id':'string'})
a=pd.read_csv(r/'acs_pa.csv',dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
g=gpd.read_file(r/'tracts_pa.gpkg')
print('versions',gpd.__version__,shapely.__version__,pyproj.__version__)
print('h rows',len(h),'states',h.state.value_counts().head(5).to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
print('PA hospitals',len(h[h.state.eq('PA')]),'open PA',len(h[h.state.eq('PA') & h.status.str.upper().eq('OPEN')]))
print('types open PA',h[h.state.eq('PA') & h.status.str.upper().eq('OPEN')].type.value_counts(dropna=False).to_dict())
print('ACS rows',len(a),'tract rows',len(g),'ACS Centre',a[(a.state=='42')&(a.county=='027')].shape, 'geo Centre',g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].shape)
print('hospital coordinate missing/invalid PA open', h[h.state.eq('PA')&h.status.str.upper().eq('OPEN')][['latitude','longitude']].isna().sum().to_dict())
print('duplicates ids',h.hospital_id.duplicated().sum(),'ACS duplicate geoid',a.GEOID.duplicated().sum(),'geo duplicate',g.GEOID.duplicated().sum())
print('pop dtype',a.total_population_est.dtype,'nulls',a.total_population_est.isna().sum())
print('centre acs subset sample',a[(a.state=='42')&(a.county=='027')][['NAME','GEOID','total_population_est']].head().to_string(index=False))
