import geopandas as gpd, numpy as np, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_pa.gpkg'); c=gpd.read_file(root/'counties.geojson'); p=c.loc[c.GEOID=='42027'].geometry.iloc[0]
idx=r.sindex.query(p,predicate='intersects')
cl=r.geometry.iloc[idx].intersection(p)
clproj=gpd.GeoSeries(cl.array,crs=r.crs).to_crs(26918)
lens=clproj.length
print('intersects',len(idx),'zero src clips',int((cl.length==0).sum()),'zero reprojected lengths',int((lens==0).sum()),'min max',lens.min(),lens.max(),'sum km',lens.sum()/1000)
for k in cl.index[lens==0]: print(k,r.loc[k,'LINEARID'],cl.loc[k].wkt[:200])