import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(os.path.join(p,'tracts_az.gpkg'),rows=3); r=gpd.read_file(os.path.join(p,'roads_az.gpkg'),rows=3)
print(t.crs,t.dtypes, t.drop(columns='geometry').to_string(index=False));print(r.crs,r.dtypes,r.drop(columns='geometry').to_string(index=False))