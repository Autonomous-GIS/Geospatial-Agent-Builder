import os, pandas as pd, geopandas as gpd
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); print(h.shape); print(h.dtypes.to_dict()); print('FL',h.state.value_counts().head())
print('Miami-Dade rows',len(h[(h.state=='FL')&(h.county.str.upper()=='MIAMI-DADE')]))
mi=h[(h.state=='FL')&(h.county.str.upper()=='MIAMI-DADE')]
print(mi[['hospital_id','name','county','latitude','longitude','beds','type','status']].to_string(index=False))
g=gpd.read_file(p+'/tracts_fl.gpkg');print('\ntract count',len(g),'CRS',g.crs, 'geom',g.geom_type.value_counts().to_dict()); print(g.columns.tolist());print(g.head(2).drop(columns='geometry').to_string(index=False)); print(g.dtypes.to_dict())