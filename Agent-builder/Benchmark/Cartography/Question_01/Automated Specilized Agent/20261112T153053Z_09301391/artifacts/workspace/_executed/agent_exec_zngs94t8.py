import json, os, geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg')
meta=json.load(open(p+'.metadata.json'))
print(meta)
gdf=gpd.read_file(p)
print(gdf.shape, gdf.crs, list(gdf.columns))
print(gdf.head().to_string())
print(gdf.dtypes.to_string())