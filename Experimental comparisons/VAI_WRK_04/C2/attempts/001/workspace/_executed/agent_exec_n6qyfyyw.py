import os, csv, numpy as np, rasterio, fiona
from rasterio.features import rasterize
from rasterio.windows import transform as wintrans
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import transform as st
ws=os.environ['AGENT_WORKSPACE']; data_dir=os.environ['AGENT_DATA_DIR']
# Independently recompute by rasterizing each tract separately and county separately.
with rasterio.open(os.path.join(data_dir,'landcover_pa.tif')) as ds:
 with fiona.open(os.path.join(data_dir,'tracts_pa.gpkg'),layer='tracts') as src:
  feats=[f for f in src if f['properties']['STATEFP']=='42' and f['properties']['COUNTYFP']=='027']
  tf=Transformer.from_crs(src.crs_wkt or src.crs,ds.crs,always_xy=True)
  tr=[(f['properties']['GEOID'],st(tf.transform,shape(f['geometry']))) for f in feats]
 with fiona.open(os.path.join(data_dir,'counties.geojson')) as src:
  f=[f for f in src if f['properties']['GEOID']=='42027'][0]
  cf=Transformer.from_crs(src.crs_wkt or src.crs,ds.crs,always_xy=True)
  county=st(cf.transform,shape(f['geometry']))
 # same overall window sized from geometries; explicit from geometry bounds via rasterio.features.geometry_window
 from rasterio.features import geometry_window
 geoms=[mapping(county)]+[mapping(g) for _,g in tr]
 win=geometry_window(ds,geoms).round_offsets().round_lengths()
 trans=wintrans(win,ds.transform); h,w=int(win.height),int(win.width)
 a=ds.read(1,window=win); valid=(ds.read_masks(1,window=win)>0)
 c=rasterize([(mapping(county),1)],out_shape=(h,w),transform=trans,fill=0,dtype='uint8',all_touched=False).astype(bool)
 exp={}
 for geoid,g in tr:
  m=rasterize([(mapping(g),1)],out_shape=(h,w),transform=trans,fill=0,dtype='uint8',all_touched=False).astype(bool)
  v=a[m&valid]; vcounty=a[m&c&valid]
  exp[geoid]=(len(v),int(np.count_nonzero(v!=11)),int(np.count_nonzero(np.isin(v,[21,22,23,24]))),len(vcounty),int(np.count_nonzero(np.isin(vcounty,[21,22,23,24]))))
 direct=a[c&valid]
with open(os.path.join(ws,'tract_reconciliation.csv')) as f: rows=list(csv.DictReader(f))
cr={r['GEOID']:r for r in rows if r['record_type']=='TRACT'}
errors=[]
for geoid,x in exp.items():
 r=cr[geoid]
 observed=(int(r['valid_pixel_count']),int(r['land_pixel_count']),int(r['developed_pixel_count']))
 if observed!=x[:3]: errors.append((geoid,observed,x[:3]))
# direct numbers independent
print('independent tract validation errors',errors[:3], 'count',len(errors))
print('independent county valid/land/developed',len(direct),int(np.count_nonzero(direct!=11)),int(np.count_nonzero(np.isin(direct,[21,22,23,24]))))
print('independent window equality', (int(win.row_off),int(win.col_off),int(win.height),int(win.width)))