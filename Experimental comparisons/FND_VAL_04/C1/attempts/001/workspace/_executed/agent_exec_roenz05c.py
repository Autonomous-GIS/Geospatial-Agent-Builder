import geopandas as gpd,os,pandas as pd,numpy as np
root=os.environ['AGENT_DATA_DIR']; roads=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','MTFCC','county_geoid'])
print('linearid unique',roads.LINEARID.nunique(),len(roads),roads.LINEARID.isna().sum())
