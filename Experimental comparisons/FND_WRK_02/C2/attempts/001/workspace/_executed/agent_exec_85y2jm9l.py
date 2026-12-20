import os,geopandas as gpd,pandas as pd,numpy as np,rasterio
from rasterio.mask import mask
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'tracts_pa.gpkg'); g=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].to_crs(5070); vals=[]
with rasterio.open(D/'landcover_pa.tif') as r:
 for _,row in g.iterrows():
  z,_=mask(r,[row.geometry.__geo_interface__],crop=True,all_touched=True,filled=False); a=z[0].compressed(); v=a[a!=0]; land=v[v!=11]; vals.append(np.isin(land,[21,22,23,24]).sum()/len(land))
d=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str}); d=d[d.GEOID.str.startswith('42027')]; q=g[['GEOID']].merge(d[['GEOID','poverty_universe_est','below_poverty_est']],on='GEOID'); pr=100*q.below_poverty_est/q.poverty_universe_est.replace(0,np.nan); medp=pr.median(); v0=[]
with rasterio.open(D/'landcover_pa.tif') as r:
 for _,row in g.iterrows():
  z,_=mask(r,[row.geometry.__geo_interface__],crop=True,all_touched=False,filled=False); a=z[0].compressed(); v=a[a!=0]; land=v[v!=11]; v0.append(np.isin(land,[21,22,23,24]).sum()/len(land))
for label,v in [('center',v0),('all_touched',vals)]:
 threshold=np.median(v); sel=set(q.loc[(pr>medp)&(np.array(v)>threshold),'GEOID']); print(label,threshold,len(sel),sorted(sel))
print('delta shares max',max(abs(np.array(vals)-np.array(v0))))