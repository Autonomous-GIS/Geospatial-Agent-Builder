import pandas as pd, geopandas as gpd, pathlib, os, json, importlib.metadata
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(r/'hospitals.csv')
print('status',d.status.value_counts(dropna=False).to_dict()); print('state florida records',len(d[d.state.eq('FL')]),d[d.state.eq('FL')].county.value_counts().head(20).to_dict())
print('county_fips=12011',len(d[d.county_fips.eq(12011)])); print(d[d.county_fips.eq(12011)].to_string(index=False))
print('by identity combos target-like')
print(d[(d.state.eq('FL')) & (d.county.str.contains('Broward',case=False,na=False))].to_string(index=False))
counties=gpd.read_file(r/'counties.geojson'); print(counties.loc[counties.GEOID.eq('12011'),['GEOID','NAME','STATEFP','COUNTYFP']].to_string(index=False))
print('deps', {x:importlib.metadata.version(x) for x in ['pandas','geopandas','shapely','pyproj','pyogrio']})