import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv'); print(h.status.value_counts(dropna=False).to_string()); print(h.state.value_counts().head(10).to_dict()); print('PA',len(h[h.state=='PA']));
c=gpd.read_file(p+'/counties.geojson'); print(c[c.GEOID.astype(str)=='42027'][['GEOID','NAME']])
a=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str}); print(a[a.GEOID.str.startswith('42027')].shape, a[a.GEOID.str.startswith('42027')].total_population_est.sum());
print(h[(h.state=='PA') & (h.status=='OPEN')].to_string(index=False))