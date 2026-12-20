import geopandas as gpd,pathlib,os,numpy as np
from pyproj import Geod
root=pathlib.Path(os.environ['AGENT_DATA_DIR']);r=gpd.read_file(root/'roads_pa.gpkg',layer='roads');r=r[r.county_geoid=='42027'].reset_index(drop=True)
pr=r.to_crs('EPSG:32128'); lens=pr.length;geod=Geod(ellps='WGS84');gl=r.geometry.map(geod.geometry_length)
for target in [300,1000,50000]:
 i=int((lens-target).abs().idxmin()); print(i,r.LINEARID.iloc[i],lens.iloc[i],gl.iloc[i],(lens.iloc[i]/gl.iloc[i]-1)*100)
