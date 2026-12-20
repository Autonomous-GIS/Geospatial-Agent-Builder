import os, pandas as pd, json, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(D/'pm25_daily.csv',parse_dates=['date_local'])
wa=d[(d.state_fips.eq(53)) & (d.date_local.dt.year.eq(2024)) & d.pm25_daily_mean.notna()].copy()
p=wa.groupby(['county_fips','site_num','date_local','poc'],as_index=False).pm25_daily_mean.mean().rename(columns={'pm25_daily_mean':'poc_value'})
s=p.groupby(['county_fips','site_num','date_local'],as_index=False).poc_value.mean().rename(columns={'poc_value':'site_day'})
site=s.groupby(['county_fips','site_num']).site_day.agg(['mean','size']).reset_index()
manual=s.groupby('county_fips').site_day.agg(peak='max',pooled='mean',site_days='size'); manual['typical']=site.groupby('county_fips')['mean'].mean()
manual['peak_rank']=manual.peak.rank(ascending=False,method='min'); manual['typical_rank']=manual.typical.rank(ascending=False,method='min')
r=pd.read_csv(W/'results.csv'); r['county_fips']=r.county_fips.astype(str).str.zfill(3); r=r.set_index('county_fips')
for fips,v in manual.iterrows():
 q=r.loc[f'{fips:03d}']; assert np.isclose(v.peak,q.peak_site_day_pm25_ug_m3,atol=.0005); assert np.isclose(v.typical,q.typical_equal_site_mean_pm25_ug_m3,atol=.0005); assert v.peak_rank==q.peak_rank and v.typical_rank==q.typical_rank
geo=json.load(open(D/'counties.geojson')); counties=[f for f in geo['features'] if str(f['properties'].get('STATEFP')).zfill(2)=='53']
print({'source_rows':len(d),'WA_2024_rows':len(wa),'dates':[str(wa.date_local.min().date()),str(wa.date_local.max().date())], 'units':wa.units.unique().tolist(),'durations':wa.sample_duration.value_counts().to_dict(),'WA_counties_geometry':len(counties),'distinct_site_days':len(s),'physical_sites':site[['county_fips','site_num']].drop_duplicates().shape[0], 'manual_county_matches':len(manual),'note_words':len((W/'decision_note.md').read_text().split())})
print(r[r.peak_rank.notna()][['county_name','peak_site_day_pm25_ug_m3','peak_rank','typical_equal_site_mean_pm25_ug_m3','typical_rank','n_sites','site_min_valid_days','site_max_valid_days']].sort_values('peak_rank').to_string())