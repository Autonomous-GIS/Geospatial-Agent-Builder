import os, pathlib, pandas as pd, numpy as np, json, hashlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(root/'pm25_daily.csv',dtype={c:str for c in ['state_fips','county_fips','site_num','poc']})
for c,w in [('state_fips',2),('county_fips',3),('site_num',4),('poc',2)]: raw[c]=raw[c].str.zfill(w)
raw['date_local']=pd.to_datetime(raw.date_local)
pa=raw[(raw.state_fips=='42')&(raw.date_local.dt.year==2024)]
assert len(pa)==40693 and pa.units.nunique()==1
ok=pa[pa.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
key=['state_fips','county_fips','site_num']
assert len(ok)==21110
assert not ok.duplicated(key+['date_local','poc']).any()
sd=ok.groupby(key+['date_local'],as_index=False).pm25_daily_mean.mean()
annual=sd.groupby(key).pm25_daily_mean.mean().rename('recalc')
out=pd.read_csv(ws/'map_data.csv',dtype={c:str for c in key})
check=out.set_index(key).join(annual)
print('independent row/key counts',len(pa),len(ok),sd.shape[0],len(out),'all means equal',np.allclose(check.pm25_2024_mean,check.recalc,atol=1e-8,rtol=0))
print('county matches',out.county_match.sum(),'coverage',out.valid_site_days.min(),out.valid_site_days.median(),out.valid_site_days.max(),'mean range',out.pm25_2024_mean.min(),out.pm25_2024_mean.max())
print('files',[(n,(ws/n).is_file(),(ws/n).stat().st_size if (ws/n).exists() else 0) for n in ['map.png','map_data.csv','decision_note.md','analysis.py']])
print('note_words',len((ws/'decision_note.md').read_text().split()))
