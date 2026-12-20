from pathlib import Path
import os, csv, subprocess, sys, json, hashlib
import rasterio, numpy as np, geopandas as gpd
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import box
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
required=['county_landcover.tif','metadata.csv','decision_note.md','analysis.py']
print('artifacts',[(n,(ws/n).exists(),(ws/n).stat().st_size if (ws/n).exists() else None) for n in required])
note=(ws/'decision_note.md').read_text(); print('note_words',len(note.split()))
meta={r['key']:r['value'] for r in csv.DictReader(open(ws/'metadata.csv'))}
print('metadata_rows',len(meta),'important', {k:meta.get(k) for k in ['county_geoid','source_raster_crs','source_pixel_size','source_nodata','source_date_or_product','output_dimensions','county_selected_cells','selected_source_nodata_cells','crop_cells_outside_county','valid_county_cells','validation']})
# Reproducibility rerun.
r=subprocess.run([sys.executable,str(ws/'analysis.py')],capture_output=True,text=True)
print('rerun',r.returncode,r.stdout.strip(),r.stderr.strip())
# Tiny deterministic semantics test on unique values and explicit nodata.
arr=np.array([[1,2,3,4],[5,0,7,8],[9,10,11,12],[13,14,15,16]],dtype=np.uint8)
transform=from_origin(0,4,1,1)
geom=box(1.1,1.1,2.9,2.9)
with MemoryFile() as mem:
 with mem.open(driver='GTiff',height=4,width=4,count=1,dtype='uint8',crs='EPSG:5070',transform=transform,nodata=0) as ds:
  ds.write(arr,1)
  cm,ct=mask(ds,[geom.__geo_interface__],crop=True,all_touched=False,filled=False)
  center=geometry_mask([geom.__geo_interface__],out_shape=(4,4),transform=transform,invert=True,all_touched=False)
  touched=geometry_mask([geom.__geo_interface__],out_shape=(4,4),transform=transform,invert=True,all_touched=True)
  got=(~np.ma.getmaskarray(cm[0]))
  print('tiny center cells',int(center.sum()),'touched',int(touched.sum()),'center valid excluding nodata',int(got.sum()),'selected vals',cm.compressed().tolist(),'crop_transform',ct)
  assert int(center.sum())==4 and int(touched.sum())==16 # polygon touches adjacent rows/cols; all touched 16
  assert int(got.sum())==3 and sorted(cm.compressed().tolist())==[7,10,11]
# File output values/mask metadata independent scan
with rasterio.open(ws/'county_landcover.tif') as d:
 a=d.read(1); m=d.read_masks(1)>0
 print('out shape/crs/nodata/compression',a.shape,d.crs,d.nodata,d.compression,'valid mask count',int(m.sum()),'all valid nonzero',bool(np.all(a[m]!=0)),'all invalid nodata',bool(np.all(a[~m]==d.nodata)))
 assert int(m.sum())==int(meta['valid_county_cells'])
