import os, pathlib, pandas as pd, geopandas as gpd, json, numpy as np
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
source=pd.read_csv(root/'pm25_daily.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'})
out=pd.read_csv(w/'observations.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string','county_source_geoid':'string','county_spatial_geoid':'string','county_for_comparison':'string'})
sites=gpd.read_file(w/'sites.gpkg')
pa=source[(source.state_fips=='42') & source.date_local.astype('string').str.startswith('2024')].copy()
print('source dimensions/year/state',len(source),len(pa),pa.date_local.min(),pa.date_local.max(),pa.state_fips.unique().tolist())
print('units/durations',pa.units.value_counts().to_dict(),pa.sample_duration.value_counts().to_dict())
print('obs output row fields',len(out.columns),'rows',len(out),'source line range',out.source_csv_line.min(),out.source_csv_line.max())
# Match every exported row back to source row and fields
src_index=source.copy(); src_index['_line']=src_index.index+2
m=out.merge(src_index,left_on='source_csv_line',right_on='_line',suffixes=('_o','_s'),validate='one_to_one')
checks=['state_fips','county_fips','site_num','poc','latitude','longitude','date_local','pm25_daily_mean','units','observation_count','sample_duration']
print('source rows exact all fields',len(m)==len(out),{c:bool(m[c+'_o'].equals(m[c+'_s'])) for c in checks})
print('selected',int(out.comparison_usable.sum()),out[out.comparison_usable].sample_duration.value_counts().to_dict(),'site-days',out[out.comparison_usable].groupby(['site_id','date_local']).ngroups)
print('statuses',out.comparison_record_status.value_counts().to_dict())
print('counts/durations selected observation count',out[out.comparison_usable].groupby(['sample_duration','observation_count']).size().to_dict())
# Paired values, grouped by site/channel/day
keys=['state_fips','county_fips','site_num','poc','date_local']
p=pa[pa.sample_duration.isin(['1 HOUR','24-HR BLK AVG'])].pivot(index=keys,columns='sample_duration',values='pm25_daily_mean').dropna()
diff=(p['1 HOUR']-p['24-HR BLK AVG']).abs()
print('pairs/max difference',len(p),float(diff.max()),'all <= 0.1',bool((diff<=.1).all()))
# map selected rows checks and site inventory
print('site id unique/geometries/crs',sites.site_id.nunique(),len(sites),sites.geometry.notna().all(),sites.crs)
print('county conflicts',int((sites.county_source_geoid!=sites.county_spatial_geoid).sum()),sites.county_assignment_status.value_counts().to_dict())
print('counties supported',out.loc[out.comparison_usable,'county_for_comparison'].nunique(),'site count range/county',sites.groupby('county_source_geoid').size().min(),sites.groupby('county_source_geoid').size().max())
# file size and note word count
print('note words',len((w/'decision_note.md').read_text().split()))
