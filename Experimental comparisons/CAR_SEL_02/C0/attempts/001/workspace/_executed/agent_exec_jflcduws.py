import os,pandas as pd,json,importlib.util
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(D+'/hospitals.csv'); pop=pd.read_csv(D+'/county_population.csv');
tx=h[h.state.eq('TX')]
print('TX n',len(tx),'statuses',tx.status.value_counts(dropna=False).to_dict(),'types',tx.type.value_counts().head(12).to_dict())
print(tx[['county','county_fips','latitude','longitude']].head(10).to_string(index=False))
print('coord ranges',tx.latitude.min(),tx.latitude.max(),tx.longitude.min(),tx.longitude.max())
print('county pop tx',pop[pop.state_name.eq('Texas')].shape, pop[pop.state_name.eq('Texas')].head())
print('deps', {x:bool(importlib.util.find_spec(x)) for x in ['geopandas','shapely','matplotlib','contextily']})
