import os, pathlib, pandas as pd, geopandas as gpd
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(base/'hospitals.csv',dtype=str); c=gpd.read_file(base/'counties.geojson')
print('states hospitals',h.state.value_counts().to_dict())
print('TX rows',int((h.state=='TX').sum()))
tx=h[h.state=='TX'].copy(); print('county raw examples/counts',tx.county.value_counts().head(30).to_dict()); print('fips sample',tx.county_fips.value_counts().head(20).to_dict()); print('state+county inconsistencies?',tx[['county','county_fips']].drop_duplicates().head(20).to_dict('records'))
print('county ref states',c.STATEFP.value_counts().to_dict()); print('TX ref count',sum(c.STATEFP=='48')); print(c[c.STATEFP=='48'][['GEOID','STATEFP','COUNTYFP','NAME','LSAD','CENSUSAREA']].head(10).to_string(index=False))
print('TX hospitals coords ranges',tx[['latitude','longitude']].astype(float).agg(['min','max']).to_dict()); print('hospital IDs dup',tx.hospital_id.duplicated().sum()); print('null geom candidate',tx[['latitude','longitude']].isna().sum().to_dict())
print('county names TX duplicate?',c[c.STATEFP=='48'].NAME.duplicated().sum()); print('geo validity',c.geometry.is_valid.value_counts().to_dict(), 'empty', c.geometry.is_empty.sum())