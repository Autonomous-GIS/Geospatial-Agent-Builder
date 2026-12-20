import os, geopandas as gpd, pandas as pd, numpy as np, math, json
from scipy.stats import spearmanr
from shapely.geometry import Polygon, MultiPolygon
src=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(src); f=g.loc[g.STATEFP=='12'].copy().to_crs('EPSG:3086')
print(f.crs, f.shape, f.geometry.is_valid.all(), f.geom_type.value_counts().to_dict())

def calc(x):
    A=x.area; P=x.length; hull=x.convex_hull; rect=x.minimum_rotated_rectangle
    coords=list(rect.exterior.coords)[:-1] if rect.geom_type=='Polygon' else []
    edges=[math.hypot(coords[(i+1)%4][0]-coords[i][0], coords[(i+1)%4][1]-coords[i][1]) for i in range(4)] if len(coords)==4 else [0,0,0,0]
    lo=min(edges); hi=max(edges)
    w=x.bounds[2]-x.bounds[0]; h=x.bounds[3]-x.bounds[1]
    return {'area_m2':A,'perimeter_m':P,'circularity':4*math.pi*A/P**2 if P else np.nan,
      'solidity':A/hull.area if hull.area else np.nan,'rect_fill':A/rect.area if rect.area else np.nan,
      'elongation':hi/lo if lo else np.nan, 'bbox_fill':A/(w*h) if w*h else np.nan,
      'convexity':hull.length/P if P else np.nan}
scens={'EPSG3086_raw':f.geometry.values}
# transform to 5070
scens['EPSG5070_raw']=f.to_crs('EPSG:5070').geometry.values
for tol in [250,1000]: scens[f'EPSG3086_simplify{tol}m']= [x.simplify(tol,preserve_topology=True) for x in f.geometry]
for s, geoms in scens.items():
 print(s,'empty',sum(x.is_empty for x in geoms),'invalid',sum(not x.is_valid for x in geoms),'types',pd.Series([x.geom_type for x in geoms]).value_counts().to_dict())
