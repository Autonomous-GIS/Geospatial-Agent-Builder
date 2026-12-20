import os,pandas as pd, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(os.path.join(root,'acs_az.csv'),dtype='string')
print('n',len(a)); print('county counts',a.county.value_counts(dropna=False).to_dict()); print('state',a.state.value_counts(dropna=False).to_dict());
print(a[a.county=='021'].to_string(index=False))