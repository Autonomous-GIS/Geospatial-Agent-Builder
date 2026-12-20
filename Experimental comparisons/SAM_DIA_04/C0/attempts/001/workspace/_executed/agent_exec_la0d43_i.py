import geopandas as gpd,rasterio,numpy as np,os
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
D=os.environ['AGENT_DATA_DIR']; c=gpd.read_file(D+'/tracts_az.gpkg'); c=c[(c.STATEFP=='04')&(c.COUNTYFP=='005')].to_crs(5070)
with rasterio.open(D+'/landcover_az.tif') as ds:
 w=from_bounds(*c.total_bounds,transform=ds.transform).round_offsets().round_lengths(); a=ds.read(1,window=w); t=ds.window_transform(w)
 out=[]
 for _,r in c.iterrows():
  m=geometry_mask([r.geometry],out_shape=a.shape,transform=t,invert=True,all_touched=False)
  v=m&(a!=0); d=v&(a>=21)&(a<=24)
  out.append((r.GEOID,v.sum(),d.sum(),100*d.sum()/v.sum()))
 print(out[:10]);print('averages',np.mean([x[3] for x in out]),sum(x[2] for x in out)/sum(x[1] for x in out)*100)
