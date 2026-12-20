import os, geopandas as gpd,pandas as pd,numpy as np,rasterio
from rasterio.mask import mask
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'tracts_pa.gpkg'); g=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].copy(); g=g.to_crs(5070)
d=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str}); d=d[d.GEOID.str.startswith('42027')].copy()
m=g.merge(d,on='GEOID',validate='one_to_one'); print('merged',m.shape,'missing poverty',m[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict()); print('zero universe', (m.poverty_universe_est==0).sum());
poverty=100*m.below_poverty_est/m.poverty_universe_est
print('poverty med',poverty.median(),'range',poverty.min(),poverty.max());
records=[]
with rasterio.open(D/'landcover_pa.tif') as r:
 for _,row in m.iterrows():
  try: out,trans=mask(r,[row.geometry.__geo_interface__],crop=True,all_touched=False,filled=False)
  except ValueError as e: print('fail',row.GEOID,e);continue
  a=out[0].compressed()
  valid=a[a!=0]; land=valid[valid!=11]; dev=np.isin(land,[21,22,23,24])
  records.append((row.GEOID,len(a),len(valid),np.sum(valid==11),len(land),int(dev.sum()), row.ALAND))
print('sample',records[:5]); print('coverage valid proportion estimated',[(x[0],round(x[2]*900/x[6],3) if x[6] else None) for x in records[:3]])
land_counts=np.array([r[4] for r in records]); dev_counts=np.array([r[5] for r in records]); shares=dev_counts/land_counts
print('valid raster records',len(records),'share median',np.median(shares),'range',shares.min(),shares.max()); print('coverage ratio min,max',min(r[2]*900/r[6] for r in records),max(r[2]*900/r[6] for r in records))