import os, json, numpy as np, pandas as pd, geopandas as gpd, rasterio
from rasterio.features import geometry_window, rasterize
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
acs=pd.read_csv(p/'acs_pa.csv',dtype={'GEOID':str,'state':str,'county':str,'tract':str})
acs=acs[(acs.state=='42')&(acs.county=='027')].copy()
polys=gpd.read_file(p/'tracts_pa.gpkg')
polys=polys[(polys.STATEFP=='42')&(polys.COUNTYFP=='027')].copy()
assert len(acs)==len(polys)==41 and acs.GEOID.is_unique and polys.GEOID.is_unique
assert set(acs.GEOID)==set(polys.GEOID)
# Estimate poverty rate; a zero poverty universe is undefined and stays missing.
acs['poverty_rate_pct']=np.where(acs.poverty_universe_est>0,100*acs.below_poverty_est/acs.poverty_universe_est,np.nan)
# Estimate land cover fraction by 30m pixel-center assignment in the landcover grid.
with rasterio.open(p/'landcover_pa.tif') as ds:
    if ds.crs is None: raise ValueError('Land-cover raster has no CRS')
    workgeom=polys.to_crs(ds.crs)
    rows=[]
    for r in workgeom.itertuples():
        win=geometry_window(ds,[r.geometry.__geo_interface__])
        ar=ds.read(1,window=win)
        inside=rasterize([(r.geometry,1)],out_shape=ar.shape,transform=ds.window_transform(win),fill=0,dtype='uint8').astype(bool)
        v=ar[inside]
        # 0 is raster NoData; NLCD-style class 11 is open water, not land.
        land=(v!=0)&(v!=11)
        developed=np.isin(v,[21,22,23,24])
        nland=int(land.sum()); ndev=int(developed.sum())
        rows.append({'GEOID':r.GEOID,'landcover_land_pixels':nland,'developed_pixels':ndev,
                     'developed_land_share':ndev/nland if nland else np.nan})
    raster_crs=ds.crs.to_string(); raster_res=ds.res
metrics=pd.DataFrame(rows)
df=acs.merge(metrics,on='GEOID',validate='one_to_one')
poverty_median=float(df.poverty_rate_pct.median(skipna=True))
land_median=float(df.developed_land_share.median(skipna=True))
df['poverty_above_median']=df.poverty_rate_pct.notna() & (df.poverty_rate_pct>poverty_median)
df['developed_share_above_median']=df.developed_land_share.notna() & (df.developed_land_share>land_median)
df['jointly_above_median']=df.poverty_above_median & df.developed_share_above_median
df['poverty_data_valid']=df.poverty_rate_pct.notna()
df['poverty_county_tract_median_pct']=poverty_median
df['developed_share_county_tract_median']=land_median
# Rename/select output fields
outdf=df.rename(columns={'NAME':'tract_name','total_population_est':'total_population_est','poverty_universe_est':'poverty_universe_est','below_poverty_est':'below_poverty_est'})[[
 'GEOID','tract_name','total_population_est','poverty_universe_est','below_poverty_est','poverty_rate_pct','poverty_data_valid',
 'landcover_land_pixels','developed_pixels','developed_land_share','poverty_county_tract_median_pct','developed_share_county_tract_median',
 'poverty_above_median','developed_share_above_median','jointly_above_median']].copy()
# Attach results to county polygons, retain original tract attributes/CRS.
result=polys.merge(outdf,on='GEOID',validate='one_to_one')
# Save all county tracts to support transparent comparison; flags identify the requested set.
outdf.sort_values('GEOID').to_csv(out/'tract_joint_screen.csv',index=False,float_format='%.8f')
result.to_file(out/'tract_joint_screen.gpkg',layer='tract_joint_screen',driver='GPKG')
# Summary info for docs / QA
selected=outdf[outdf.jointly_above_median].sort_values('GEOID')
print('medians',poverty_median,land_median,'n valid poverty',int(df.poverty_rate_pct.notna().sum()),'tracts',len(df),'selected',len(selected))
print(selected[['GEOID','tract_name','poverty_rate_pct','developed_land_share']].to_string(index=False))
print('invalid poverty geoid',df.loc[df.poverty_rate_pct.isna(),'GEOID'].tolist())
print('share range',df.developed_land_share.min(),df.developed_land_share.max(),'pixel denominator min',metrics.landcover_land_pixels.min())
print('outputs',[(f.name,f.stat().st_size) for f in [out/'tract_joint_screen.csv',out/'tract_joint_screen.gpkg']])