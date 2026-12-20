import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg')
try:
 x=gpd.read_file(p, where="county_geoid = '42027'")
 print(len(x),x.crs,x.MTFCC.value_counts().to_dict())
except Exception as e: print(type(e),e)
