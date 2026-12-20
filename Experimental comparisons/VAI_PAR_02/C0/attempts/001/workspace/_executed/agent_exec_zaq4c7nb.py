import pandas as pd, os, geopandas as gpd
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
fl=h[h.state.eq('FL')]
print('Florida',fl.shape,fl.county.value_counts().head(20).to_string())
mi=fl[fl.county.str.upper().eq('MIAMI-DADE') | fl.county.str.upper().eq('DADE')]
print('county hits',mi.shape); print(mi[['name','county','county_fips','latitude','longitude','beds','type','status']].to_string(index=False))
g=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_fl.gpkg'))
print(g.shape, g.crs);print(g.columns.to_list()); print(g.head(2).to_string())