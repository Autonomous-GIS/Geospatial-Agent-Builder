import geopandas as gpd, pathlib, os, pandas as pd, numpy as np
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
r=r[r.MTFCC.str.startswith('S1') & r.MTFCC.ne('S1820')].copy().to_crs(26912)
h=r.geometry.normalize().to_wkb(hex=True)
print('records',len(r),'distinct normalized geometry',h.nunique(),'duplicate geometries records',int(h.duplicated(keep=False).sum()))
if h.duplicated().any():
 print(r.loc[h.duplicated(keep=False),['LINEARID','MTFCC']].head(10).to_string(index=False))