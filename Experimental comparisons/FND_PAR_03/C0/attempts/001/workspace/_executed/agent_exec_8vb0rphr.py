import geopandas as gpd, os, pandas as pd, numpy as np, shapely
from scipy.stats import spearmanr
src=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(src)
fl=g[g.STATEFP=='12'].copy().to_crs('EPSG:3086').reset_index(drop=True)
print(fl[['NAME','GEOID']].shape,fl.geometry.is_valid.sum(),fl.geometry.is_empty.sum())
print(fl.geometry.geom_type.value_counts())
