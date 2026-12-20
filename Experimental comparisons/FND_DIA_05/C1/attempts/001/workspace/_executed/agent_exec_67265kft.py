import os, pandas as pd, json, numpy as np, hashlib
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(D/'pm25_daily.csv',parse_dates=['date_local'])
wa=d[(d.state_fips.eq(53)) & (d.date_local.dt.year.eq(2024)) & d.pm25_daily_mean.notna()].copy()
# Independent recomputation, preserving script's stated two-stage collapse
p=wa.groupby(['county_fips','site_num','date_local','poc']).pm25_daily_mean.mean().rename('poc').reset_index()
s=p.groupby(['county_fips','site_num','date_local']).poc.mean().rename('sd').reset_index()
site=s.groupby(['county_fips','site_num']).sd.agg(['mean','size']).reset_index()
manual=s.groupby('county_fips').sd.agg(['max','mean','size'])
manual['typical']=site.groupby('county_fips')['mean'].mean()
manual['peak_rank']=manual['max'].rank(ascending=False,method='min')
manual['typical_rank']=manual['typical'].rank(ascending=False,method='min')
r=pd.read_csv(W/'results.csv').set_index('county_fips')
matched=0
for fips, v in manual.iterrows():
 key=f'{fips:03d}'; q=r.loc[key]
 assert np.isclose(v['max'],q.peak_site_day_pm25_ug_m3,atol=.0005)
 assert np.isclose(v.typical,q.typical_equal_site_mean_pm25_ug_m3,atol=.0005)
 assert v.peak_rank==q.peak_rank and v.typical_rank==q.typical_rank
 matched+=1
geo=json.load(open(D/'counties.geojson')); counties=[f for f in geo['features'] if str(f['properties'].get('STATEFP')).zfill(2)=='53']
print({'all_source_rows':len(d),'WA_2024_rows':len(wa),'dates':[str(wa.date_local.min().date()),str(wa.date_local.max().date())], 'units':wa.units.unique().tolist(),'durations':wa.sample_duration.value_counts().to_dict(),'WA counties geometry':len(counties),'distinct site_days':len(s),'physical sites':site.county_fips.nunique() if False else site[['county_fips','site_num']].drop_duplicates().shape[0], 'manual county matches':matched,'output bytes':{n:(W/n).stat().st_size for n in ['results.csv','decision_note.md','analysis.py']},'max note words':len((W/'decision_note.md').read_text().split())})
print('rank table')
print(r[r.peak_rank.notna()][['county_name','peak_site_day_pm25_ug_m3','peak_rank','typical_equal_site_mean_pm25_ug_m3','typical_rank','n_sites','site_min_valid_days','site_max_valid_days']].sort_values('peak_rank').to_string())