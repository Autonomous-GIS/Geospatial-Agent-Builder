import os,csv,json,sys,tempfile
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.transform import from_origin
from shapely.geometry import box
w=Path(os.environ['AGENT_WORKSPACE'])
d=Path(os.environ['AGENT_DATA_DIR'])
print('deliverables')
for f in ['analysis.py','results.csv','decision_note.md']:
 p=w/f; print(f,p.exists(),p.stat().st_size if p.exists() else None)
print('\nanalysis source:')
print((w/'analysis.py').read_text())
print('\nCSV:')
print((w/'results.csv').read_text())
print('\nnotes words',len((w/'decision_note.md').read_text().split()))
# Independent recomputation on real raster using explicit raster mask + center mask
from rasterio.mask import mask
zones=gpd.read_file(d/'counties.geojson')
sel=zones[(zones.NAME=='Centre') & (zones.STATEFP.astype(str).str.zfill(2)=='42')]
with rasterio.open(d/'landcover_pa.tif') as src:
 geom=sel.to_crs(src.crs).geometry.iloc[0]
 clipped,_=mask(src,[geom],indexes=1,crop=True,all_touched=False,filled=False)
 v=np.asarray(clipped.data)[~np.ma.getmaskarray(clipped)]
 codes,counts=np.unique(v,return_counts=True)
 independent={int(k):int(n) for k,n in zip(codes,counts)}
out={int(r['class_code']):int(r['count']) for r in csv.DictReader((w/'results.csv').open())}
print('\nindependent_matches',out==independent,'valid',len(v),'distinct',len(independent))
# Tiny synthetic data test: included valid zero, negative/sparse classes, nodata, center boundary, overlap not relevant here.
tmp=w/'_validation';tmp.mkdir(exist_ok=True)
rp=tmp/'tiny.tif'; zp=tmp/'tiny.geojson'; op=tmp/'tiny.csv'
a=np.array([[0,-3,1000000,9],[5,5,5,5],[7,7,7,7]],dtype=np.int32)
with rasterio.open(rp,'w',driver='GTiff',height=3,width=4,count=1,dtype='int32',crs='EPSG:5070',transform=from_origin(0,30,10,10),nodata=-999) as ds: ds.write(a,1)
# centers of first 3 columns in a 25m-wide x full-height polygon; selects six cells, plus nodata excluded? 
# polygon covers x=0..25 and all rows: cell centers x=5,15,25; edge behavior x=25 may fall on boundary. use x=24 to take first 2 cols.
gdf=gpd.GeoDataFrame({'NAME':['Centre'],'STATEFP':['42']},geometry=[box(0,0,24,30)],crs='EPSG:5070')
gdf.to_file(zp,driver='GeoJSON')
# raster input geographic geometry source CRS is same EPSG5070; test function called directly
sys.path.insert(0,str(w)); import analysis
rows=analysis.summarize_landcover(rp,zp,op)
print('tiny counts',[(r['class_code'],r['count']) for r in rows],'N',rows[0]['valid_cell_total'])
print('tiny CSV',op.read_text())
