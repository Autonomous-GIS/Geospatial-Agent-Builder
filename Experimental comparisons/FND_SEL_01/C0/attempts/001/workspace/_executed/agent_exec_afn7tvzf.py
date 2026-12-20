import os, geopandas as gpd, pandas as pd
p=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(p+'/tracts_pa.gpkg'); c=gpd.read_file(p+'/counties.geojson'); h=pd.read_csv(p+'/hospitals.csv')
print('tract',len(t),t.crs,t.columns.tolist());print(t.drop(columns='geometry').head(3).to_string(index=False));
print('unique county around Centre', t[t.astype(str).apply(lambda x:x.str.contains('Centre|42027').any(),axis=1)].drop(columns='geometry').head(20).to_string(index=False))
print('county Centre',c[c.NAME.str.contains('Centre',case=False)][['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False))
print('hospital PA',h[h.state.eq('PA')].shape, h[h.state.eq('PA')].status.value_counts(dropna=False).to_dict()); print(h[(h.state.eq('PA')) & h.county.str.contains('Centre',case=False,na=False)].to_string(index=False))