import geopandas as gpd, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
print(gpd.__version__)
counties=gpd.read_file(p+'/counties.geojson'); print(counties.shape,counties.crs,counties.columns); print(counties.head(2).to_string())
roads=gpd.read_file(p+'/roads_wa.gpkg'); print(roads.shape,roads.crs,roads.columns); print(roads.head(2).to_string())
pop=pd.read_csv(p+'/county_population.csv'); print(pop.shape,pop.columns); print(pop.head().to_string())