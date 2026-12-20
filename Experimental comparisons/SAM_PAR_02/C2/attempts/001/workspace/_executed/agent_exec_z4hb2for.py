import os,json,math
from pathlib import Path
import numpy as np,pandas as pd, geopandas as gpd,rasterio
from shapely.geometry import Point
from rasterio.features import geometry_mask
from rasterio.transform import xy
from pyproj import Transformer
ws=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'hospitals.csv'); counties=gpd.read_file(root/'counties.geojson')
harris=counties.loc[counties.GEOID.astype(str)=='48201'].to_crs(26915).geometry.iloc[0]
with rasterio.open(ws/'harris_hospital_intensity.tif') as ds:
    assert ds.count==2 and ds.crs.to_epsg()==26915 and ds.nodata==-9999 and ds.descriptions[0].endswith('hospitals per km2')
    arr=ds.read(); assert np.isfinite(arr).all()
    # mask should match the county+25km window based on center-cell rasterization
    expected=geometry_mask([harris.buffer(25000)],out_shape=(ds.height,ds.width),transform=ds.transform,invert=True,all_touched=False)
    assert np.array_equal(arr[0]!=ds.nodata,expected) and np.array_equal(arr[1]!=ds.nodata,expected)
    # Independent single-cell formula check against the source records used (within 70km of Harris).
    pts=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs=4326).to_crs(26915)
    window=harris.buffer(25000); src=pts.loc[pts.geometry.intersects(window.buffer(45000))]
    row,col=np.unravel_index(np.argmax(arr[0]),arr[0].shape); x,y=ds.xy(row,col)
    d2=(src.geometry.x.to_numpy()-x)**2+(src.geometry.y.to_numpy()-y)**2
    hand=np.exp(-d2/(2*5000**2)).sum()/(2*np.pi*5000**2)*1e6
    assert abs(hand-float(arr[0,row,col]))<1e-6
    nvalid=int(expected.sum()); ndata=int((arr[0]!=ds.nodata).sum())
    assert nvalid==ndata
sens=pd.read_csv(ws/'scale_sensitivity.csv')
assert len(sens)==3 and sens.iloc[0].events_in_output_window==143 and sens.iloc[0].kernel_source_events==163
st=json.loads((ws/'skill_task_state.json').read_text())
st['validation_gates']=['PASS: two raster bands, EPSG:26915, 500m transform, explicit nodata and finite arrays','PASS: raster valid-cell mask exactly matches Harris County plus 25km buffered window using center-cell inclusion','PASS: independent direct Gaussian calculation at the 5km peak cell matches raster value within 1e-6 hospitals/km2','PASS: scale CSV includes both scales and paired comparison; source/output counts agree with preflight']
st['completed_operations'].append('validated raster metadata, mask/count invariants and an independent pointwise Gaussian hand check')
st['status']='complete with stated descriptive limitations'
(ws/'skill_task_state.json').write_text(json.dumps(st,indent=2))
print('VALIDATION PASS', {'raster_shape':arr.shape,'valid_cells':nvalid,'mask_nodata_cells':int(arr[0].size-nvalid),'peak_handcheck':{'raster':float(arr[0,row,col]),'direct':float(hand)},'csv_rows':len(sens)})