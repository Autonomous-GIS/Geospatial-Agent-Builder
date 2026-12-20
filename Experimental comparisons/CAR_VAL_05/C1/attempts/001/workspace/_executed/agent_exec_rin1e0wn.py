import os, pathlib, pandas as pd, numpy as np, json, subprocess, hashlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); data=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for n in ['map.png','map_data.csv','decision_note.md','analysis.py']:
 p=w/n; print(n, p.exists(), p.stat().st_size if p.exists() else None)
print('note words',len((w/'decision_note.md').read_text().split()))
m=pd.read_csv(w/'map_data.csv')
print('csv rows',len(m),'id unique',m.site_id.is_unique,'nulls',m.isna().sum().sum(),'means',m.pm25_2024_mean.min(),m.pm25_2024_mean.max(),'days',m.valid_days.min(),m.valid_days.max())
df=pd.read_csv(data/'pm25_daily.csv',parse_dates=['date_local'])
x=df[(df.state_fips==42)&(df.date_local.dt.year==2024)].copy()
print('raw counts',len(df),len(x),'duration/unit',x.sample_duration.value_counts().to_dict(),x.units.unique())
# independent recomputation
k=['state_fips','county_fips','site_num']
pocday=x.groupby(k+['poc','date_local'],as_index=False).pm25_daily_mean.mean()
sd=pocday.groupby(k+['date_local'],as_index=False).pm25_poc_day.mean() if 'pm25_poc_day' in pocday else None
