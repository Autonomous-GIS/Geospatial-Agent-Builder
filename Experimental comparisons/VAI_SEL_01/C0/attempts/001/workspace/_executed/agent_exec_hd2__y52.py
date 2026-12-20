import os, pandas as pd, geopandas as gpd
root=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(os.path.join(root,f)); print('\n',f,d.shape, d.dtypes); print(d.head(3).to_string(index=False))
g=gpd.read_file(os.path.join(root,'tracts_az.gpkg')); print('\ntracts',g.shape,g.crs,g.columns.tolist()); print(g.head(2).drop(columns='geometry').to_string(index=False)); print('geom',g.geometry.geom_type.value_counts().to_dict())
c=gpd.read_file(os.path.join(root,'counties.geojson')); print('\ncounties',c.shape,c.crs,c.columns.tolist()); print(c.head(2).drop(columns='geometry').to_string(index=False))