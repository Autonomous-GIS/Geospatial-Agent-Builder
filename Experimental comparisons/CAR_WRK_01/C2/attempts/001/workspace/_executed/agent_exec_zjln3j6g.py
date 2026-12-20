import os, rasterio, numpy as np, pandas as pd, geopandas as gpd
from rasterio.mask import mask
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_pa.gpkg'); tr=g[(g.STATEFP=='42')&(g.COUNTYFP=='027')].copy(); tr['GEOID']=tr.GEOID.astype(str); trp=tr.to_crs(5070)
with rasterio.open(root/'landcover_pa.tif') as src:
 data=[]
 for _,row in trp.iterrows():
  arr, transform=mask(src,[row.geometry.__geo_interface__],crop=True,filled=False,all_touched=False)
  a=arr[0].compressed().astype(int); valid=a!=0
  developed=np.isin(a,[21,22,23,24])
  nvalid=int(valid.sum()); ndev=int((valid&developed).sum());
  data.append((row.GEOID,nvalid,ndev,ndev/nvalid*100 if nvalid else np.nan, nvalid*900))
land=pd.DataFrame(data,columns=['GEOID','lc_valid_pixels','developed_pixels','developed_share_pct','valid_pixel_area_m2'])
acs=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str}); ac=acs[(acs.state.astype(str)=='42')&(acs.county.astype(str)=='027')].copy()
ac['poverty_rate_pct']=100*ac.below_poverty_est/ac.poverty_universe_est
merged=ac.merge(land,on='GEOID',validate='one_to_one')
print('poverty range/quantiles',merged.poverty_rate_pct.min(),merged.poverty_rate_pct.max(),merged.poverty_rate_pct.quantile([.25,.5,.75,.9]).to_dict())
print('developed range/quantiles',merged.developed_share_pct.min(),merged.developed_share_pct.max(),merged.developed_share_pct.quantile([.25,.5,.75,.9]).to_dict())
print('missing / denominator',merged.poverty_rate_pct.isna().sum(),(merged.poverty_universe_est<=0).sum(),'pixels zero', (merged.lc_valid_pixels==0).sum())
print('coverage pixel area/ALAND ratio quantiles', (merged.valid_pixel_area_m2/ tr.set_index('GEOID').loc[merged.GEOID].ALAND.to_numpy()).quantile([0,.1,.5,.9,1]).to_dict())
print(merged[['GEOID','NAME','poverty_rate_pct','developed_share_pct','lc_valid_pixels']].sort_values('GEOID').to_string(index=False))