import geopandas as gpd,pandas as pd,os
D=os.environ['AGENT_DATA_DIR'];
t=gpd.read_file(os.path.join(D,'tracts_wa.gpkg')); r=gpd.read_file(os.path.join(D,'roads_wa.gpkg')); a=pd.read_csv(os.path.join(D,'acs_wa.csv'))
print('tracts',t.shape,t.crs, t.columns.tolist(),t.COUNTYFP.value_counts().head())
print('roads',r.shape,r.crs,r.columns.tolist()); print(r.dtypes.to_string()); print(r.drop(columns='geometry').head(8).to_string())
print('acs',a.shape,a.columns.tolist());print(a.head(4).to_string(index=False));