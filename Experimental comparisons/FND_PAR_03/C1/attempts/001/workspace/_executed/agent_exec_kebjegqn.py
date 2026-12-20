import os, geopandas as gpd, pandas as pd, numpy as np, shapely, math
from scipy.stats import spearmanr
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(p); f=g[g.STATEFP=='12'].copy(); print('multipart',sum(f.geom_type=='MultiPolygon'),'holes',sum(len(poly.interiors) for geom in f.geometry for poly in (geom.geoms if geom.geom_type=='MultiPolygon' else [geom])))
print('bounds',f.total_bounds)
