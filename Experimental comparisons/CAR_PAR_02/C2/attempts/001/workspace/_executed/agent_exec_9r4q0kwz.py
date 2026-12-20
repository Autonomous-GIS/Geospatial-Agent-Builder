import os, pandas as pd, json
from pathlib import Path
import geopandas as gpd
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
raw=pd.read_csv(d/'pm25_daily.csv',parse_dates=['date_local'])
sel=raw[(raw.state_fips==53)&(raw.date_local.dt.year==2024)&(raw.sample_duration=='24-HR BLK AVG')].copy()
sel['site_key']=sel.state_fips.astype(str).str.zfill(2)+'-'+sel.county_fips.astype(str).str.zfill(3)+'-'+sel.site_num.astype(str).str.zfill(4)
ch=sel.groupby(['site_key','poc']).pm25_daily_mean.mean().reset_index(name='poc_mean')
ind=ch.groupby('site_key').poc_mean.mean().sort_index()
out=pd.read_csv(w/'mapped_site_values.csv').set_index('site_key').sort_index()
checks={'inputs_exist':all((d/n).exists() for n in ['pm25_daily.csv','counties.geojson']),
 'row_count':len(raw),'date_range':[str(raw.date_local.min().date()),str(raw.date_local.max().date())],
 'selected_rows':len(sel),'selected_units':sel.units.unique().tolist(),'selected_duration':sel.sample_duration.unique().tolist(),
 'selected_duplicates':int(sel.duplicated(['state_fips','county_fips','site_num','poc','date_local','sample_duration']).sum()),
 'missing_required':int(sel[['county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','units']].isna().sum().sum()),
 'channels':int(sel[['site_key','poc']].drop_duplicates().shape[0]),'sites':int(sel.site_key.nunique()),
 'all_site_values_match_independent_recalc':bool(ind.index.equals(out.index) and (ind-out.mean_of_poc_means_ug_m3).abs().max()<1e-10),
 'records_sum_csv':int(out.n_retained_daily_records.sum()),'dates_minmax_csv':[int(out.n_unique_dates.min()),int(out.n_unique_dates.max())],
 'site_value_minmax_csv':[float(out.mean_of_poc_means_ug_m3.min()),float(out.mean_of_poc_means_ug_m3.max())],
 'output_files':{n:(w/n).stat().st_size for n in ['wa_monitor_map.png','mapped_site_values.csv','map_methods.md']}}
geo=gpd.read_file(d/'counties.geojson')
checks['county_crs']=str(geo.crs); checks['wa_counties']=int((geo.STATEFP.astype(str).str.zfill(2)=='53').sum())
md=(w/'map_methods.md').read_text(); checks['method_key_claims']={k:(k in md) for k in ['24-HR BLK AVG','24 HOUR','1 HOUR','EPSG:4326','EPSG:3857','Source date/time semantics','not an interpolated concentration surface']}
print(json.dumps(checks,indent=2))