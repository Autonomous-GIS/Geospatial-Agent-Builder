import os,pandas as pd,geopandas as gpd,pathlib
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(D/'hospitals.csv'); t=gpd.read_file(D/'tracts_fl.gpkg')
print('tracts',t.shape,'crs',t.crs,'cols',list(t.columns)); print(t.head(3).drop(columns='geometry').to_string(index=False)); print(t.dtypes.to_string())
print('states',h.state.value_counts().head(8).to_dict()); print('FL county rows',h[(h.state=='FL') & h.county.str.contains('Miami',case=False,na=False)].shape)
print(h[h.state.eq('FL') & h.county.str.contains('Miami',case=False,na=False)].to_string(index=False))
print('types',h.type.value_counts(dropna=False).to_dict()); print('status',h.status.value_counts(dropna=False).to_dict())
