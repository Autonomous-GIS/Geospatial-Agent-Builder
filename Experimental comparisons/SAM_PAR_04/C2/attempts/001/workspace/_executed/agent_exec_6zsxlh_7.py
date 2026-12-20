import os,pathlib,geopandas as gpd,pandas as pd,numpy as np, math
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=pd.read_csv(root/'hospitals.csv');h=h[(h.state=='PA')&(h.county.str.casefold()=='centre')&(h.status.str.upper()=='OPEN')]
bbox=(h.longitude.min()-.03,h.latitude.min()-.03,h.longitude.max()+.03,h.latitude.max()+.03)
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',bbox=bbox)
print('local roads',len(r),'null',r.geometry.isna().sum(),'empty',r.geometry.is_empty.sum(),'valid',r.geometry.is_valid.sum(),'invalid',(~r.geometry.is_valid).sum(),'geomtypes',r.geom_type.value_counts().to_dict())
print('hospital coord bounds',h.latitude.min(),h.latitude.max(),h.longitude.min(),h.longitude.max())
print('classes',r.MTFCC.value_counts().to_dict())
