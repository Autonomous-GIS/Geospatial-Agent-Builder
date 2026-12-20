import os,sys,csv,subprocess
from pathlib import Path
import numpy as np,rasterio,geopandas as gpd
from rasterio.transform import from_origin
from shapely.geometry import box
w=Path(os.environ['AGENT_WORKSPACE']);d=Path(os.environ['AGENT_DATA_DIR'])
# rerun production analysis
subprocess.run([sys.executable,str(w/'analysis.py'),str(d/'landcover_pa.tif'),str(d/'counties.geojson'),str(w/'results.csv')],check=True,capture_output=True,text=True)
rows=list(csv.DictReader((w/'results.csv').open()))
assert sum(int(x['count']) for x in rows)==3211251
assert all(int(x['valid_cell_total'])==3211251 for x in rows)
assert abs(sum(float(x['percent']) for x in rows)-100)<1e-10
# Empty-scope case: valid county geometry, but all raster cells nodata.
t=w/'_validation'; rp=t/'empty.tif';zp=t/'tiny.geojson'; op=t/'empty.csv'
with rasterio.open(rp,'w',driver='GTiff',height=3,width=4,count=1,dtype='int32',crs='EPSG:5070',transform=from_origin(0,30,10,10),nodata=-999) as ds: ds.write(np.full((3,4),-999,dtype=np.int32),1)
sys.path.insert(0,str(w));import analysis
empty=analysis.summarize_landcover(rp,zp,op)
assert len(empty)==1 and empty[0]['count']==0 and empty[0]['percent'] is None and empty[0]['valid_cell_total']==0
print('production classes',len(rows),'count total',sum(int(x['count']) for x in rows),'share total',sum(float(x['percent']) for x in rows))
print('empty scope record',empty)
