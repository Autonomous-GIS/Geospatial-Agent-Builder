# examine logical counts from same county window and summarize per input
import geopandas as gpd,rasterio,numpy as np,os
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(D+'/tracts_az.gpkg'); c=c[(c.STATEFP=='04')&(c.COUNTYFP=='005')].to_crs(5070)
with rasterio.open(D+'/landcover_az.tif') as ds:
 w=from_bounds(*c.total_bounds,transform=ds.transform).round_offsets().round_lengths(); a=ds.read(1,window=w); t=ds.window_transform(w)
 m=geometry_mask([c.geometry.unary_union],out_shape=a.shape,transform=t,invert=True)
 print('inside',m.sum(),'valid', (m&(a!=0)).sum())
 for i in [21,22,23,24]:print(i,((m)&(a==i)).sum())
 print('range',((m)&(a>=21)&(a<=24)).sum(), 'sum classes',sum(((m)&(a==i)).sum() for i in [21,22,23,24]))
 print('bad assignment check',np.unique(a[m],return_counts=True)[0][:30])