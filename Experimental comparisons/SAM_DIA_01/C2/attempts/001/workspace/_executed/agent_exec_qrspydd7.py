import geopandas as gpd, pathlib, os, numpy as np, pandas as pd
from pyproj import Geod
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(root/'roads_pa.gpkg',layer='roads',columns=['LINEARID','county_geoid']); roads=roads[roads.county_geoid=='42027'].reset_index(drop=True)
proj=roads.to_crs('EPSG:26918'); lens=proj.length
geod=Geod(ellps='WGS84'); gl=roads.geometry.map(geod.geometry_length)
for target in [100,300,1000,50000]:
    i=int((lens-target).abs().idxmin())
    print(target, i, lens.iloc[i],gl.iloc[i], (lens.iloc[i]/gl.iloc[i]-1)*100, roads.LINEARID.iloc[i])
