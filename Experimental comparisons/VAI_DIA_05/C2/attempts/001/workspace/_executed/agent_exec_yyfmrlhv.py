import os,pandas as pd, numpy as np, pathlib,json
from shapely.geometry import shape,Point
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(D/'pm25_daily.csv')
raw['date_local']=pd.to_datetime(raw.date_local,errors='coerce')
z=raw[(raw.state_fips==12)&raw.county_fips.isin([11,86])&(raw.date_local>='2024-01-01')&(raw.date_local<'2025-01-01')].copy()
assert len(z)==5141 and set(z.units)=={'Micrograms/cubic meter (LC)'}
assert z.pm25_daily_mean.notna().all()
p=z[z.sample_duration.eq('24-HR BLK AVG')]
sd=p.groupby(['county_fips','site_num','date_local']).pm25_daily_mean.mean()
print('records',len(z),'date span',z.date_local.min(),z.date_local.max(),'durations',z.sample_duration.value_counts().to_dict())
print('primary rows',len(p),'site counts',p.groupby('county_fips').site_num.nunique().to_dict(),'site days',sd.groupby(level=0).size().to_dict(),'site date ranges',p.groupby('county_fips').date_local.nunique().to_dict())
print('county site-day means',sd.groupby(level=0).mean().to_dict())
print('equal site means',sd.groupby(level=[0,1]).mean().groupby(level=0).mean().to_dict())
# one row per day: aggregate sites separately and same-date differences
cd=sd.groupby(level=[0,2]).mean().unstack(0)
diff=cd[86]-cd[11]
print('daily paired',len(diff),int((diff>0).sum()),int((diff<0).sum()),int((diff==0).sum()),'avg diff',diff.mean(),'median',diff.median())
print('Jan1 remove site-day difference',sd.loc[(86,slice(None),slice(None))].droplevel([0,1]).mean() if False else 'calculated in file')
# validate geometry sites
with open(D/'counties.geojson') as f: gj=json.load(f)
polys={ft['properties']['GEOID']:shape(ft['geometry']) for ft in gj['features'] if ft['properties'].get('GEOID') in {'12011','12086'}}
site=p[['county_fips','site_num','latitude','longitude']].drop_duplicates()
print('site points',[(int(r.county_fips),int(r.site_num),polys['12011' if r.county_fips==11 else '12086'].covers(Point(r.longitude,r.latitude))) for r in site.itertuples()])
# outputs validations
r=pd.read_csv(W/'results.csv'); note=(W/'decision_note.md').read_text(); script=(W/'analysis.py').read_text()
print('requested artifacts',[(x,(W/x).is_file(),(W/x).stat().st_size if (W/x).exists() else None) for x in ['results.csv','decision_note.md','analysis.py']])
print('note_words',len(note.split()),'analysis lines',len(script.splitlines()),'csv shape',r.shape)
print('primary row',r[r.analysis=='primary_24hr_block'][['broward_site_day_mean','miami_dade_site_day_mean','site_day_difference_miami_minus_broward','broward_equal_site_mean','miami_dade_equal_site_mean','equal_site_difference_miami_minus_broward']].to_dict('records'))