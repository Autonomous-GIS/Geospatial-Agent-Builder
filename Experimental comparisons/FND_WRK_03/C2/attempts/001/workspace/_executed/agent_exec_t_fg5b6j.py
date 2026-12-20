import os, numpy as np, geopandas as gpd, rasterio
from pathlib import Path
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import box
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
tr=gpd.read_file(D/'tracts_pa.gpkg'); co=gpd.read_file(D/'counties.geojson'); co['GEOID']=co.GEOID.astype(str).str.zfill(5); tr['GEOID']=tr.GEOID.astype(str).str.zfill(11)
co=co[co.STATEFP.astype(str).str.zfill(2)=='42'].to_crs('EPSG:5070'); tr=tr.to_crs('EPSG:5070')
with rasterio.open(D/'landcover_pa.tif') as r:
 b=r.bounds; footprint=box(b.left,b.bottom,b.right,b.top)
 print('raster bounds',b,'PA county bounds',co.total_bounds,'county area km2',co.geometry.area.sum()/1e6)
 print('county geometry outside raster km2',sum(g.difference(footprint).area for g in co.geometry)/1e6)
 def inside_and_nodata(g):
  arr,trans=mask(r,[g],crop=True,all_touched=False,filled=False)
  a=arr[0]
  inside=geometry_mask([g],out_shape=a.shape,transform=trans,invert=True,all_touched=False)
  vals=a.data
  return int(inside.sum()),int((inside & (vals==r.nodata)).sum()),int((inside & np.isin(vals,[21,22,23,24])).sum()),int((inside & ~np.ma.getmaskarray(a)).sum())
 cc=np.array([inside_and_nodata(g) for g in co.geometry]); print('county center cell counts sum geometry, nodata, developed, valid',cc.sum(axis=0).tolist(),'nodata pct expected',cc[:,1].sum()/cc[:,0].sum()*100)
 tc=np.array([inside_and_nodata(g) for g in tr.geometry]); print('tract individual sums',tc.sum(axis=0).tolist(),'nodata pct',tc[:,1].sum()/tc[:,0].sum()*100)
 print('county polygons nodata >0 count',int((cc[:,1]>0).sum()), 'max nodata',int(cc[:,1].max()))
