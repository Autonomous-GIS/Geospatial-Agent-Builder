import os, geopandas as gpd, pandas as pd, numpy as np
w=os.environ['AGENT_WORKSPACE']; gp=gpd.read_file(os.path.join(w,'screening.gpkg'),layer='county_screening'); d=pd.read_csv(os.path.join(w,'county_shape_sensitivity.csv'))
print('GPKG',gp.shape,gp.crs,gp.GEOID.nunique(),gp.geometry.is_valid.all(),gp.geometry.is_empty.sum())
print('CSV',d.shape,d.GEOID.nunique(),d.scenario.nunique(),d.metric.nunique(),d.isna().sum().sum())
print('scenario counts',d.groupby('scenario').size().to_dict(),'metric counts',d.groupby('metric').size().to_dict())
for c in ['circularity','solidity','rotated_rect_fill','bbox_fill']:
 print(c,float(gp[c].min()),float(gp[c].max()))
print('elongation',float(gp.elongation.min()),'positive area perimeter',bool((gp.area_km2>0).all()),bool((gp.perimeter_km>0).all()))
print('outputs',[(x,os.path.getsize(os.path.join(w,x))) for x in ['county_shape_sensitivity.csv','screening.gpkg','assumptions.md']])
