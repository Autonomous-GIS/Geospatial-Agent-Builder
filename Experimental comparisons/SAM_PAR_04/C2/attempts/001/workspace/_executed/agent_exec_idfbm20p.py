import os,pathlib,geopandas as gpd,numpy as np
from pyproj import Geod
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); h=__import__('pandas').read_csv(root/'hospitals.csv'); h=h[(h.state=='PA')&(h.county=='Centre')&(h.status=='OPEN')]
bbox=(h.longitude.min()-.03,h.latitude.min()-.03,h.longitude.max()+.03,h.latitude.max()+.03)
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',bbox=bbox)
s=r.sample(20,random_state=42)
g=Geod(ellps='WGS84')
errs=[]
for geom in s.geometry:
 proj=gpd.GeoSeries([geom],crs=4326).to_crs(32618).iloc[0].length
 geolen=0
 coords=list(geom.coords)
 for (x1,y1),(x2,y2) in zip(coords,coords[1:]): geolen += g.inv(x1,y1,x2,y2)[2]
 if geolen: errs.append((proj-geolen)/geolen*100)
print('sample relative planar-vs-geodesic pct',min(errs),max(errs),np.mean(errs))
