import os, rasterio, numpy as np, pandas as pd, geopandas as gpd
from rasterio.mask import mask
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_pa.gpkg'); tr=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].copy(); tr['GEOID']=tr.GEOID.astype(str); trp=tr.to_crs(5070)
with rasterio.open(root/'landcover_pa.tif') as src:
 data=[]
 for _,row in trp.iterrows():
  arr,_=mask(src,[row.geometry.__geo_interface__],crop=True,filled=False,all_touched=False)
  a=arr[0].compressed().astype(int); valid=a!=0; developed=np.isin(a,[21,22,23,24]); nvalid=int(valid.sum()); ndev=int((valid&developed).sum())
  data.append((row.GEOID,nvalid,ndev,ndev/nvalid*100 if nvalid else np.nan,nvalid*900))
land=pd.DataFrame(data,columns=['GEOID','lc_valid_pixels','developed_pixels','developed_share_pct','valid_pixel_area_m2'])
acs=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str}); acs['county']=acs.county.astype(str).str.zfill(3); ac=acs[(acs.state.astype(str).str.zfill(2)=='42')&(acs.county=='027')].copy()
ac['poverty_rate_pct']=100*ac.below_poverty_est/ac.poverty_universe_est
merged=ac.merge(land,on='GEOID',validate='one_to_one').merge(tr[['GEOID','ALAND','NAME']],on='GEOID',validate='one_to_one')
print('rows',len(merged),'missing',merged.isna().sum().to_dict())
for col in ['poverty_rate_pct','developed_share_pct']:
 print(col,merged[col].min(),merged[col].max(),merged[col].quantile([.25,.5,.75,.9]).round(2).to_dict())
print('pixel area / land area', (merged.valid_pixel_area_m2/merged.ALAND).quantile([0,.1,.5,.9,1]).round(3).to_dict())
print(merged[['GEOID','NAME','poverty_rate_pct','developed_share_pct','lc_valid_pixels']].sort_values('GEOID').to_string(index=False))