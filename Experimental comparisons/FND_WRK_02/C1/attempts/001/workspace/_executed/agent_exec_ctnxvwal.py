import os, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.features import geometry_window, rasterize
from rasterio.windows import Window
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); w=Path(os.environ['AGENT_WORKSPACE'])
acs=pd.read_csv(p/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str})
county=acs[(acs.state=='42')&(acs.county=='027')].copy()
county['poverty_rate_pct']=100*county.below_poverty_est/county.poverty_universe_est
tracts=gpd.read_file(p/'tracts_pa.gpkg')
ct=tracts[(tracts.STATEFP=='42')&(tracts.COUNTYFP=='027')].copy()
assert len(county)==41 and len(ct)==41
assert set(county.GEOID)==set(ct.GEOID)
with rasterio.open(p/'landcover_pa.tif') as ds:
    print('grid',ds.crs,ds.res,'nodata',ds.nodata,'transform',ds.transform)
    ct=ct.to_crs(ds.crs)
    results=[]
    for row in ct.itertuples():
        geom=row.geometry
        win=geometry_window(ds,[geom.__geo_interface__],boundless=False)
        arr=ds.read(1,window=win)
        trans=ds.window_transform(win)
        mask=rasterize([(geom,1)],out_shape=arr.shape,transform=trans,fill=0,dtype='uint8').astype(bool)
        vals=arr[mask]
        valid=vals!=0
        n=int(valid.sum()); dev=int(np.isin(vals[valid],[21,22,23,24]).sum())
        results.append((row.GEOID,n,dev,dev/n if n else np.nan))
land=pd.DataFrame(results,columns=['GEOID','landcover_valid_pixels','developed_pixels','developed_land_share'])
county=county.merge(land,on='GEOID',validate='one_to_one')
poverty_med=county.poverty_rate_pct.median(); developed_med=county.developed_land_share.median()
county['poverty_above_median']=county.poverty_rate_pct>poverty_med
county['developed_share_above_median']=county.developed_land_share>developed_med
county['jointly_above_median']=county.poverty_above_median & county.developed_share_above_median
print('medians',poverty_med,developed_med)
print('joint',int(county.jointly_above_median.sum()))
print(county.loc[county.jointly_above_median,['GEOID','NAME','poverty_rate_pct','developed_land_share']].sort_values('GEOID').to_string(index=False))
print('poverty missing',county[['poverty_universe_est','below_poverty_est']].isna().sum().to_dict(),'zeros', (county.poverty_universe_est==0).sum())
print('developed range',county.developed_land_share.min(),county.developed_land_share.max(),'valid px',county.landcover_valid_pixels.min(),county.landcover_valid_pixels.max())
print('ALAND comparison valid area ratio', (county.landcover_valid_pixels*900 / ct.set_index('GEOID').ALAND.reindex(county.GEOID).values).describe().to_dict())