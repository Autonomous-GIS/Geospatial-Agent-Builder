import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(p))
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'))
print(h.shape, h.columns.tolist()); print(h.head().to_string())
g=gpd.read_file(p)
print(g.shape,g.crs,g.columns.tolist()); print(g.head().drop(columns='geometry').to_string()); print(g.geometry.geom_type.value_counts().to_dict())