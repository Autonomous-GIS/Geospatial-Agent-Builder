import os, pandas as pd, hashlib
from pathlib import Path
src=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(src)
pa=df[(df.state_fips==42)&df.date_local.str.startswith(('2023','2024'))]
print('all row counts:',pa.groupby(pa.date_local.str[:4]).size().to_dict())
print('duration year rows:')
print(pa.groupby([pa.date_local.str[:4],'sample_duration']).size().to_string())
print('Hourly obs<18 rows:',int(((pa.sample_duration=='1 HOUR')&(pa.observation_count<18)).sum()))
# Validate created CSV
r=pd.read_csv(out/'pa_pm25_analysis.csv')
print('types',r.record_type.value_counts().to_dict())
print('duplicate site-year-policy keys',r[r.record_type=='site_year'].duplicated(['policy','year','county_fips','site_num']).sum())
print('summary count',len(r[r.record_type=='state_year_summary']))
print('source units',pa.units.unique().tolist(),'duration',pa.sample_duration.unique().tolist())