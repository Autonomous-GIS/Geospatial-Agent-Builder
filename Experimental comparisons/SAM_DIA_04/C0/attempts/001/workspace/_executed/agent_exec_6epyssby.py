import geopandas as gpd, rasterio, numpy as np, os
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(D+'/tracts_az.gpkg')
co=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='005')].to_crs(5070)
print('county tracts',len(co),'valid',co.geometry.is_valid.all(),'area',co.geometry.area.sum()/1e6)
with rasterio.open(D+'/landcover_az.tif') as ds:
 print('county bounds',co.total_bounds)
 w=from_bounds(*co.total_bounds, transform=ds.transform).round_offsets().round_lengths()
 print('window',w)
 a=ds.read(1,window=w); trans=ds.window_transform(w)
 u,c=np.unique(a,return_counts=True); print('all classes window',dict(zip(u.tolist(),c.tolist())))
