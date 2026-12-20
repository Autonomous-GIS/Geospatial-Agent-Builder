import geopandas as gpd, json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg')
print(gpd.list_layers(p))
print(open(p+'.metadata.json').read()[:6000])