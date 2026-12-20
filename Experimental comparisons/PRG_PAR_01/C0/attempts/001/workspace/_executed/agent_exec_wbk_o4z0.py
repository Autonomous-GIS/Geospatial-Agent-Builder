import pandas as pd, geopandas as gpd, os
r=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(r+'/hospitals.csv')
print(h.shape, list(h.columns)); print(h.head(5).to_string())
g=gpd.read_file(r+'/tracts_wa.gpkg')
print(g.shape, g.crs, list(g.columns)); print(g.head(3).drop(columns='geometry').to_string()); print(g.geometry.geom_type.value_counts())