import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p, rows=3)
print('CRS',g.crs,'types',g.geom_type.tolist(),'columns',g.columns.tolist())
print(g.drop(columns='geometry').to_string(index=False))
h=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv'), nrows=5)
print('\nhospitals',h.columns.tolist(), '\n',h.to_string(index=False))
