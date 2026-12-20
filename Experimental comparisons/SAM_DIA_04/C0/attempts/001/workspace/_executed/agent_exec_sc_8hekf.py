import geopandas as gpd, rasterio,numpy as np,os
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; tr=gpd.read_file(D+'/tracts_az.gpkg')
co=tr[(tr.STATEFP=='04')&(tr.COUNTYFP=='005')].to_crs(5070).sort_values('GEOID')
with rasterio.open(D+'/landcover_az.tif') as ds:
 w=from_bounds(*co.total_bounds,transform=ds.transform).round_offsets().round_lengths(); a=ds.read(1,window=w); t=ds.window_transform(w)
 rows=[]
 for _,r in co.iterrows():
  m=geometry_mask([r.geometry],out_shape=a.shape,transform=t,invert=True,all_touched=False)
  valid=m&(a!=0); dev=valid & (a>=21)&(a<=24)
  rows.append((r.GEOID,int(valid.sum()),int(dev.sum()),100*dev.sum()/valid.sum() if valid.sum() else float('nan')))
 vals=np.array([x[3] for x in rows]); vs=sum(x[1] for x in rows); dsums=sum(x[2] for x in rows)
 union=unary_union(co.geometry.values)
 um=geometry_mask([union],out_shape=a.shape,transform=t,invert=True,all_touched=False)
 uv=um&(a!=0); ud=uv&(a>=21)&(a<=24)
 print('unweighted', vals.mean(),'valid-cell weighted',100*dsums/vs,'sumvalid',vs,'sumdev',dsums)
 print('direct union',100*ud.sum()/uv.sum(),'valid',uv.sum(),'developed',ud.sum())
 print('diffs',vs-uv.sum(),dsums-ud.sum())
 print('count tract pct min max median',vals.min(),vals.max(),np.median(vals))
 print('tracts boundary any valid 0?',sum(x[1]==0 for x in rows))
