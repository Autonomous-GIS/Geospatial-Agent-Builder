import geopandas as gpd,os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg')
print('exact WKB duplicate',r.geometry.to_wkb().duplicated().sum())