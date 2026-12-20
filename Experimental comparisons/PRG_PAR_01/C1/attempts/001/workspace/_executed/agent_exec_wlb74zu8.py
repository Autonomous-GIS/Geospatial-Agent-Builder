import pandas as pd, geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv')
print(h.shape, h.columns.tolist()); print(h.head().to_string()); print(h.dtypes.to_string())
g=gpd.read_file(p+'/tracts_wa.gpkg', rows=3)
print(g.shape, g.crs, g.columns.tolist()); print(g.drop(columns='geometry').head().to_string()); print(g.geom_type.tolist())