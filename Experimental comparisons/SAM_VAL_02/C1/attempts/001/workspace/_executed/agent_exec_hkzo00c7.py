import os, geopandas as gpd, pandas as pd
base=os.environ['AGENT_DATA_DIR']
gp=os.path.join(base,'tracts_az.gpkg')
print(gpd.list_layers(gp))
gdf=gpd.read_file(gp)
print(gdf.shape,gdf.crs,gdf.geom_type.value_counts(dropna=False).to_dict())
print(gdf.columns.tolist())
print(gdf.head(3).drop(columns='geometry').to_string(index=False))
h=pd.read_csv(os.path.join(base,'hospitals.csv'))
print('hospitals', h.shape, h.columns.tolist())
print(h.head().to_string(index=False))