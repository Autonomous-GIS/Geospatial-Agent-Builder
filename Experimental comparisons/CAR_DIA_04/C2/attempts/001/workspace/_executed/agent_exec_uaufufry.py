import os, geopandas as gpd, pandas as pd, pathlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(root/'tracts_az.gpkg')
d=pd.read_csv(root/'acs_az.csv')
print('geo',len(g),g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict())
print(g.head(2).drop(columns='geometry').to_string(index=False))
print('csv',len(d),d.columns.tolist())
print(d.head(4).to_string(index=False))
print(d.dtypes.to_dict())