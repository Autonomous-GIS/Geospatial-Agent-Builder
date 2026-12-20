import os,pandas as pd, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(root+'/hospitals.csv')
print(h.state.value_counts(dropna=False).head(20).to_string()); print('\nstatus',h.status.value_counts(dropna=False).to_string()); print('\ntype',h.type.value_counts(dropna=False).to_string());
print('Maricopa hospital rows',len(h[h.county_fips==4013]), 'state AZ',len(h[h.state=='AZ']))
print(h[h.county_fips==4013][['name','county','latitude','longitude','beds','type','status']].head(20).to_string(index=False))
t=gpd.read_file(root+'/tracts_az.gpkg'); print('Maricopa tracts',len(t[(t.STATEFP=='04')&(t.COUNTYFP=='013')]))
