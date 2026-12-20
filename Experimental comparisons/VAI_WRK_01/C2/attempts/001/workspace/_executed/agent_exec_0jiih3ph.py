import os,pathlib,geopandas as gpd, pandas as pd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
try:
 gdf=gpd.read_file(p/'tracts_tx.gpkg',where="STATEFP = '48' AND COUNTYFP = '453'")
 print(len(gdf),gdf[['GEOID','INTPTLAT','INTPTLON']].head(),gdf.crs)
except Exception as e: print(repr(e))
