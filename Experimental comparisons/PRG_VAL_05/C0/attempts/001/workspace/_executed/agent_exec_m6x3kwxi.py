import geopandas as gpd, os, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(D,'roads_wa.gpkg')); c=gpd.read_file(os.path.join(D,'counties.geojson'))
wa=c[c.STATEFP=='53'].copy()
print('WA counties',len(wa),wa[['GEOID','NAME']].sort_values('GEOID').to_string(index=False))
print('road state',roads.state_code.value_counts(dropna=False).to_dict(),'assigned geos',roads.county_geoid.nunique(),roads.county_geoid.isna().sum())
print('geoid not WA',sorted(set(roads.county_geoid.dropna())-set(wa.GEOID)))
print('WA missing records', sorted(set(wa.GEOID)-set(roads.county_geoid)))
print('linearids',roads.LINEARID.nunique(),'dups',roads.LINEARID.duplicated().sum(),'null ids',roads.LINEARID.isna().sum())
print('same geometry types')
