import geopandas as gpd, pandas as pd, numpy as np, pathlib, os, json
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); tr=gpd.read_file(root/'tracts_az.gpkg',layer='tracts',where="STATEFP='04' AND COUNTYFP='005'"); r=gpd.read_file(root/'roads_az.gpkg',layer='roads',where="county_geoid='04005'")
print('tract areas km2 min med max', (tr.ALAND/1e6).describe().to_dict())
print('MTFCC distribution',r.MTFCC.value_counts().sort_index().to_dict())
print('unique line id',r.LINEARID.nunique(),'rows',len(r),'duplicate ids',r.LINEARID.duplicated().sum())
# test projected clipping overlay using spatial index / overlay
trp=tr.to_crs(26912); rp=r.to_crs(26912)
print('projected bounds', trp.total_bounds)
print('geom roads total km',rp.length.sum()/1000)
