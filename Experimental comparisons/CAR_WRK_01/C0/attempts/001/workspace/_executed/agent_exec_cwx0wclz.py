import rasterio, geopandas as gpd, pandas as pd, numpy as np, os
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import mapping
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(p+'/tracts_pa.gpkg'); co=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].to_crs(5070)
with rasterio.open(p+'/landcover_pa.tif') as r:
 out=[]
 for _,row in co.iterrows():
  geom=row.geometry
  win=geometry_window(r,[mapping(geom)],boundless=True).round_offsets().round_lengths()
  a=r.read(1,window=win)
  tr=r.window_transform(win)
  inside=geometry_mask([mapping(geom)],out_shape=a.shape,transform=tr,invert=True,all_touched=False)
  vals=a[inside]; valid=vals!=0; n=int(valid.sum()); d=int(np.isin(vals,[21,22,23,24]).sum())
  out.append((row.GEOID,n,d,d/n if n else np.nan))
print(len(out),out[:3]); print('sum',sum(x[1] for x in out),'dev',sum(x[2] for x in out))
print('range',min(x[3] for x in out),max(x[3] for x in out))
ac=pd.read_csv(p+'/acs_pa.csv',dtype={'GEOID':str}); ac=ac[ac.county==27].copy(); ac['poverty_rate']=100*ac.below_poverty_est/ac.poverty_universe_est.replace(0,np.nan); print(ac[['GEOID','poverty_rate']].describe().to_string())