import os,pandas as pd, geopandas as gpd
b=os.environ['AGENT_DATA_DIR']
for f in ['acs_az.csv','county_population.csv']:
 d=pd.read_csv(os.path.join(b,f)); print('\n',f,d.shape, d.dtypes.to_dict()); print(d.head(4).to_string(index=False)); print('cols',list(d.columns))
print('\ngpkg layers',gpd.list_layers(os.path.join(b,'tracts_az.gpkg')))
g=gpd.read_file(os.path.join(b,'tracts_az.gpkg'), rows=3)
print(g.crs,g.shape,g.dtypes.to_dict()); print(g.drop(columns='geometry').to_string(index=False)); print(g.geometry.geom_type.value_counts())