import geopandas as gpd, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
print('gpkg layers',gpd.io.file.fiona.listlayers(p+'/roads_az.gpkg'))
r=gpd.read_file(p+'/roads_az.gpkg'); c=gpd.read_file(p+'/counties.geojson'); pop=pd.read_csv(p+'/county_population.csv')
print(r.shape,r.crs,r.geom_type.value_counts().to_dict(),r.columns.tolist()); print(r.head(3).to_string())
print('county',c.shape,c.crs,c.columns.tolist(),c.head(2).to_string()); print(pop.shape,pop.columns.tolist(),pop.head(5).to_string())