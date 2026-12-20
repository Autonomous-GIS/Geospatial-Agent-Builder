import geopandas as gpd, os, json
D=os.environ['AGENT_DATA_DIR']
print(open(os.path.join(D,'nta_population_brooklyn.gpkg.metadata.json')).read())
p=os.path.join(D,'nta_population_brooklyn.gpkg'); print(gpd.list_layers(p))
for lyr in gpd.list_layers(p).name:
 g=gpd.read_file(p,layer=lyr); print(lyr,len(g),g.crs,list(g.columns)); print(g.drop(columns='geometry').head(2).to_string(index=False))