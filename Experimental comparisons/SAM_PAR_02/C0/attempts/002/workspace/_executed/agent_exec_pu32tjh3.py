import geopandas as gpd, os, pandas as pd
root=os.environ['AGENT_DATA_DIR']; county=gpd.read_file(os.path.join(root,'counties.geojson'))
print(county.crs, county.total_bounds)
print(county[county.NAME.str.contains('Harris',case=False)][['GEOID','NAME','STATEFP']].to_string(index=False))
h=pd.read_csv(os.path.join(root,'hospitals.csv'))
print('states',h.state.nunique(), h.state.value_counts().head(10).to_dict()); print(h[h.county.str.lower().eq('harris')][['state','county','county_fips']].value_counts().head(20))
print(h[h.state.eq('TX')].shape, h[h.state.eq('TX')].county.value_counts().head(15).to_dict())