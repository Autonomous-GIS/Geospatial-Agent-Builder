import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
csv=os.path.join(D,'hospitals.csv'); gp=os.path.join(D,'tracts_az.gpkg')
df=pd.read_csv(csv); print(df.shape); print(df.columns.tolist()); print(df.head(5).to_string()); print(df.dtypes.to_string()); print(df['status'].value_counts(dropna=False) if 'status' in df else '');
print('layers',gpd.list_layers(gp))
