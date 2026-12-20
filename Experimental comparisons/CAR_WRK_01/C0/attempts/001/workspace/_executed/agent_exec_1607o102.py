import os, pandas as pd, geopandas as gpd, numpy as np, rasterio
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import mapping
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); out.mkdir(exist_ok=True)
ac=pd.read_csv(root/'acs_pa.csv',dtype={'GEOID':str}); ac=ac[(ac.state==42)&(ac.county==27)].copy()
tracts=gpd.read_file(root/'tracts_pa.gpkg'); county=tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].copy().to_crs(5070)
# Zonal pixel counts: assign cell by center and exclude outside-raster code 0 and open water class 11 from land denominator.
counts=[]
with rasterio.open(root/'landcover_pa.tif') as ds:
 for _, row in county.iterrows():
  win=geometry_window(ds,[mapping(row.geometry)],boundless=True).round_offsets().round_lengths()
  arr=ds.read(1,window=win); transform=ds.window_transform(win)
  inside=geometry_mask([mapping(row.geometry)],out_shape=arr.shape,transform=transform,invert=True,all_touched=False)
  vals=arr[inside]
  land=vals[(vals!=0)&(vals!=11)]
  developed=int(np.isin(land,[21,22,23,24]).sum())
  counts.append({'GEOID':row.GEOID,'land_pixels':int(land.size),'developed_pixels':developed,'developed_share_pct':100*developed/land.size if land.size else np.nan})
calc=pd.DataFrame(counts)
merged=county.merge(ac[['GEOID','NAME','total_population_est','poverty_universe_est','below_poverty_est','median_household_income_usd_est']],on='GEOID',how='left',validate='one_to_one').merge(calc,on='GEOID',validate='one_to_one')
merged['poverty_rate_pct']=100*merged.below_poverty_est/merged.poverty_universe_est.replace(0,np.nan)
print('tract count',len(merged),'poverty valid',merged.poverty_rate_pct.notna().sum(),'dev valid',merged.developed_share_pct.notna().sum())
print('developed pct',merged.developed_share_pct.describe(percentiles=[.25,.5,.75]).to_dict())
print(merged.sort_values('developed_share_pct',ascending=False)[['GEOID','NAME','land_pixels','developed_pixels','developed_share_pct']].head(4).to_string(index=False))