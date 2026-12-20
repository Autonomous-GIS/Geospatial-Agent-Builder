import os,sys,tempfile
sys.path.insert(0,os.environ['AGENT_WORKSPACE'])
from developed_area import developed_share_by_tract
import rasterio, numpy as np, fiona
from rasterio.transform import from_origin
from shapely.geometry import mapping, box
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); t=Path(tempfile.mkdtemp(dir=w))
rp=t/'test.tif'; vp=t/'test.gpkg'; op=t/'test_out.gpkg'
a=np.array([[21,22,0,255],[23,24,11,21],[0,31,24,255]],dtype='uint8')
with rasterio.open(rp,'w',driver='GTiff',height=3,width=4,count=1,dtype='uint8',crs='EPSG:5070',transform=from_origin(0,90,30,30),nodata=255,tiled=True,blockxsize=16,blockysize=16) as d: d.write(a,1)
schema={'geometry':'Polygon','properties':{'STATEFP':'str','COUNTYFP':'str','GEOID':'str'}}
with fiona.open(vp,'w',driver='GPKG',layer='tracts',schema=schema,crs='EPSG:5070') as d:
 d.write({'geometry':mapping(box(0,0,120,90)),'properties':{'STATEFP':'04','COUNTYFP':'013','GEOID':'test'}})
syn=developed_share_by_tract(rp,vp,op)
with fiona.open(op,layer='tracts') as s: res=dict(next(iter(s))['properties'])
print('synthetic_summary',syn,'properties',res)
real=developed_share_by_tract('/tmp/gis_run_6gaj9k3t/input/landcover_az.tif','/tmp/gis_run_6gaj9k3t/input/tracts_az.gpkg',w/'maricopa_developed.gpkg')
print('REAL',real)
with fiona.open(w/'maricopa_developed.gpkg',layer='tracts') as s:
 props=[dict(f['properties']) for f in s]
 print('OUTPUT',len(props),'bounds',s.bounds,'schema',s.schema)
print('share n',sum(p['developed_share'] is not None for p in props),'minmax',min(p['developed_share'] for p in props if p['developed_share'] is not None),max(p['developed_share'] for p in props if p['developed_share'] is not None))
print('areas/count check',all(abs(p['valid_area_m2']-p['valid_pixels']*900)<1e-6 and abs(p['developed_area_m2']-p['developed_pixels']*900)<1e-6 for p in props))