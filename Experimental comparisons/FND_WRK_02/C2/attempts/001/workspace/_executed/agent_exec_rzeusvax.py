import os, geopandas as gpd,pandas as pd,numpy as np,rasterio
from rasterio.mask import mask
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'tracts_pa.gpkg'); g=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].to_crs(5070).copy(); d=pd.read_csv(D/'acs_pa.csv',dtype={'GEOID':str}); d=d[d.GEOID.str.startswith('42027')].copy(); m=g.merge(d,on='GEOID',validate='one_to_one'); m['poverty_rate_pct']=100*m.below_poverty_est/m.poverty_universe_est.replace(0,np.nan)
ls=[]
with rasterio.open(D/'landcover_pa.tif') as r:
 for ix,row in m.iterrows():
  z,_=mask(r,[row.geometry.__geo_interface__],crop=True,all_touched=False,filled=False); a=z[0].compressed(); v=a[a!=0]; land=v[v!=11]; ndev=np.isin(land,[21,22,23,24]).sum(); ls.append((ix,ndev,len(land),len(v),np.isin(v,[21,22,23,24]).sum()))
for ix,n,l,v,dall in ls: m.loc[ix,'dev_share_land']=n/l; m.loc[ix,'dev_share_valid']=dall/v
pmed=m.poverty_rate_pct.median(); lmed=m.dev_share_land.median(); print('poverty missing',m.loc[m.poverty_rate_pct.isna(),['GEOID','NAME','poverty_universe_est','below_poverty_est']].to_dict('records')); print('medians',pmed,lmed); sel=m[(m.poverty_rate_pct>pmed)&(m.dev_share_land>lmed)]; print('selected',len(sel)); print(sel[['GEOID','NAME','poverty_rate_pct','dev_share_land','dev_share_valid']].sort_values('GEOID').to_string(index=False));
print('different if include water denominator',((m.poverty_rate_pct>pmed)&(m.dev_share_valid>m.dev_share_valid.median())).sum(),m.dev_share_valid.median())