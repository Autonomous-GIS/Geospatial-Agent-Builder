import os,sys,tempfile,csv
from pathlib import Path
import numpy as np,rasterio,fiona
from rasterio.transform import from_origin
from shapely.geometry import box,mapping
w=Path(os.environ['AGENT_WORKSPACE']);sys.path.insert(0,str(w))
from developed_area import developed_share_by_tract
t=Path(tempfile.mkdtemp()); rp=t/'x.tif';vp=t/'x.gpkg'; op=t/'o.gpkg'
a=np.array([[21,22,0,255],[23,24,11,21],[0,31,24,255]],dtype='uint8')
with rasterio.open(rp,'w',driver='GTiff',height=3,width=4,count=1,dtype='uint8',crs='EPSG:5070',transform=from_origin(0,90,30,30),nodata=255) as ds: ds.write(a,1)
with fiona.open(vp,'w',driver='GPKG',layer='tracts',schema={'geometry':'Polygon','properties':{'STATEFP':'str','COUNTYFP':'str'}},crs='EPSG:5070') as dst: dst.write({'geometry':mapping(box(0,0,120,90)),'properties':{'STATEFP':'04','COUNTYFP':'013'}})
s=developed_share_by_tract(rp,vp,op,chunk_shape=(2,2))
with fiona.open(op,layer='tracts') as src: p=dict(next(iter(src))['properties'])
assert p['valid_pixels']==10 and p['developed_pixels']==6 and p['developed_share']==.6
assert s['cell_area_m2']==900 and p['valid_area_m2']==9000
for f in ['developed_area.py','maricopa_developed.gpkg','validation.csv']:
 q=w/f; assert q.is_file() and q.stat().st_size>0
print('final-code fixture PASS; artifacts exist and nonempty; synthetic=',{k:p[k] for k in ('valid_pixels','developed_pixels','developed_share','valid_area_m2')})