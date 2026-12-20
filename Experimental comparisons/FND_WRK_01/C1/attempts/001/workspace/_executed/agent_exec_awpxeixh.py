import os, pandas as pd, geopandas as gpd, numpy as np, textwrap
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
# Load source without changing it; preserve leading zeros in FIPS/site codes.
df=pd.read_csv(os.path.join(D,'pm25_daily.csv'), dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
df['date_local']=pd.to_datetime(df['date_local'], errors='coerce')
# Explicit universe: Washington state daily records dated in calendar year 2024.
w=df.loc[df.state_fips.str.zfill(2).eq('53') & df.date_local.ge('2024-01-01') & df.date_local.lt('2025-01-01')].copy()
w['county_fips']=w.county_fips.str.zfill(3)
w['county_geoid']='53'+w.county_fips
# exclude nonnumeric/missing concentration values; retain zeros and negatives if present
w['pm25_daily_mean']=pd.to_numeric(w.pm25_daily_mean,errors='coerce')
w=w.loc[np.isfinite(w.pm25_daily_mean)].copy()
# Max row per county; deterministic tie break: earliest date, then site/POC/duration.
w=w.sort_values(['county_geoid','pm25_daily_mean','date_local','site_num','poc','sample_duration'],ascending=[True,False,True,True,True,True],kind='mergesort')
peak=w.drop_duplicates('county_geoid',keep='first').copy()
# Coverage statistics calculated from the complete finite-value set, not just peak rows.
cover=w.groupby('county_geoid').agg(source_rows_2024=('pm25_daily_mean','size'),observed_days_2024=('date_local','nunique'),monitor_sites_2024=('site_num','nunique'),site_poc_combinations_2024=('poc','size'))
# Correct site/POC combinations = distinct combinations (site_num + POC).
cover['site_poc_combinations_2024']=w.assign(_sitepoc=w.site_num.astype(str)+'_'+w.poc.astype(str)).groupby('county_geoid')['_sitepoc'].nunique()
peak=peak.merge(cover,on='county_geoid',how='left',validate='one_to_one')
peak=peak.rename(columns={'NAME':'county_name'})
geo=gpd.read_file(os.path.join(D,'counties.geojson'))
geo=geo.loc[(geo['STATEFP'].astype(str).str.zfill(2)=='53')].copy()
# Determine join by Census 5-character GEOID.
geo['county_geoid']=geo.GEOID.astype(str).str.zfill(5)
# Build exact output attributes with usable data types.
peak=peak.merge(geo[['county_geoid','NAME']],on='county_geoid',how='left',validate='one_to_one').rename(columns={'NAME':'county_name'})
peak=peak.sort_values(['pm25_daily_mean','county_geoid'],ascending=[False,True],kind='mergesort').reset_index(drop=True)
peak.insert(0,'rank_order',np.arange(1,len(peak)+1))
peak['peak_date_local']=peak.date_local.dt.strftime('%Y-%m-%d')
peak['pm25_units']=peak.units
fields=['rank_order','county_geoid','county_name','pm25_daily_mean','pm25_units','peak_date_local','site_num','poc','latitude','longitude','sample_duration','observation_count','source_rows_2024','observed_days_2024','monitor_sites_2024','site_poc_combinations_2024']
out=peak[fields].copy()
# Ensure coordinate selection maps to county polygon and all county codes match.
assert len(out)==12 and out.county_geoid.is_unique and out.county_name.notna().all()
assert out.pm25_daily_mean.notna().all() and out.pm25_units.nunique()==1
assert peak.shape[0]==geo.merge(peak[['county_geoid']],on='county_geoid',how='inner').shape[0]
out.to_csv(os.path.join(W,'monitored_counties_2024.csv'),index=False)
# One polygon per county with matching attributes, CRS retained (EPSG:4326).
gpkg=geo.merge(out,on='county_geoid',how='inner',validate='one_to_one')
gpkg=gpkg[['rank_order','county_geoid','county_name','pm25_daily_mean','pm25_units','peak_date_local','site_num','poc','latitude','longitude','sample_duration','observation_count','source_rows_2024','observed_days_2024','monitor_sites_2024','site_poc_combinations_2024','geometry']].sort_values('rank_order')
gpkg.to_file(os.path.join(W,'monitored_counties_2024.gpkg'),layer='county_peak_pm25_2024',driver='GPKG',index=False)
print(out[['rank_order','county_name','pm25_daily_mean','peak_date_local','site_num','sample_duration']].to_string(index=False))
print('coverage',len(w),'rows',w.date_local.min(),w.date_local.max(),'n',len(out),'crs',gpkg.crs)
