import os, pandas as pd, geopandas as gpd, pathlib, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'acs_pa.csv')
g=gpd.read_file(root/'tracts_pa.gpkg')
print('csv',df.shape,df.columns.tolist(),df.dtypes.astype(str).to_dict())
print(df.head(3).to_string(index=False))
print('geo',g.shape,g.columns.tolist(),g.crs,g.geom_type.value_counts().to_dict())
print(g.head(2).drop(columns='geometry').to_string(index=False))
print('versions', 'geopandas',gpd.__version__)
