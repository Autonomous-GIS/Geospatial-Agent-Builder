import pyogrio,os,pathlib,geopandas as gpd,pandas as pd,numpy as np
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg'
r=pyogrio.read_dataframe(p,layer='roads',fid_as_index=True,columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
print(r.index[:5],r.index.name,r.shape)
