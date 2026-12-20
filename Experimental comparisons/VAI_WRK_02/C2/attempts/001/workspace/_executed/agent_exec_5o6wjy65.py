import os, pathlib, rasterio, fiona
from shapely.geometry import shape,Polygon
from shapely.ops import transform as tr
from pyproj import Transformer
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
with fiona.open(root/'counties.geojson') as fc:
 aoi0=shape(next(f for f in fc if f['properties'].get('GEOID')=='04005')['geometry']); v=fc.crs_wkt or fc.crs
with rasterio.open(root/'landcover_az.tif') as lc,rasterio.open(root/'elevation_az.tif') as el:
 aoi=tr(Transformer.from_crs(v,lc.crs,always_xy=True).transform,aoi0)
 lfp=Polygon([lc.transform*(0,0),lc.transform*(lc.width,0),lc.transform*(lc.width,lc.height),lc.transform*(0,lc.height)])
 x0,y0,x1,y1=el.bounds; N=1000; pts=[]
 for i in range(N):pts.append((x0+(x1-x0)*i/N,y0))
 for i in range(N):pts.append((x1,y0+(y1-y0)*i/N))
 for i in range(N):pts.append((x1-(x1-x0)*i/N,y1))
 for i in range(N):pts.append((x0,y1-(y1-y0)*i/N))
 t=Transformer.from_crs(el.crs,lc.crs,always_xy=True); efp=Polygon([t.transform(*p) for p in pts])
 for name,g in [('lc',lfp),('elevation',efp),('joint',lfp.intersection(efp))]:
  ia=aoi.intersection(g).area
  print(name,'intersect_m2',repr(ia),'pct',repr(ia/aoi.area*100),'outside_km2',(aoi.area-ia)/1e6)
