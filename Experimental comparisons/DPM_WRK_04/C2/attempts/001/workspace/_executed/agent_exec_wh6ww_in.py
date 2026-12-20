from pathlib import Path
import os,csv,subprocess,sys
import rasterio,numpy as np
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import box
ws=Path(os.environ['AGENT_WORKSPACE'])
arr=np.array([[1,2,3,4],[5,0,7,8],[9,10,11,12],[13,14,15,16]],dtype='uint8')
transform=from_origin(0,4,1,1); geom=box(.9,.9,2.9,2.9)
with MemoryFile() as mem:
 with mem.open(driver='GTiff',height=4,width=4,count=1,dtype='uint8',crs='EPSG:5070',transform=transform,nodata=0) as ds:
  ds.write(arr,1)
  clipped,ct=mask(ds,[geom.__geo_interface__],crop=True,all_touched=False,filled=False)
  center=geometry_mask([geom.__geo_interface__],out_shape=(4,4),transform=transform,invert=True,all_touched=False)
  touched=geometry_mask([geom.__geo_interface__],out_shape=(4,4),transform=transform,invert=True,all_touched=True)
  valid=(~np.ma.getmaskarray(clipped[0]))
  print('tiny center',int(center.sum()),'touched',int(touched.sum()),'valid_excluding_nodata',int(valid.sum()),'values',clipped.compressed().tolist(),'crop',clipped.shape,ct)
  assert int(center.sum())==4 and int(touched.sum())==9
  assert int(valid.sum())==3 and sorted(clipped.compressed().tolist())==[7,10,11]
meta={r['key']:r['value'] for r in csv.DictReader(open(ws/'metadata.csv'))}
with rasterio.open(ws/'county_landcover.tif') as d:
 a=d.read(1); m=d.read_masks(1)>0
 print('out',a.shape,d.crs,d.nodata,d.compression,'valid',int(m.sum()),'invalid_nodata',bool(np.all(a[~m]==d.nodata)),'valid_zero_free',bool(np.all(a[m]!=0)))
 assert d.crs.to_string()=='EPSG:5070' and d.nodata==0 and int(m.sum())==3211251
 assert np.all(a[~m]==0) and np.all(a[m]!=0)
print('word_count',len((ws/'decision_note.md').read_text().split()))