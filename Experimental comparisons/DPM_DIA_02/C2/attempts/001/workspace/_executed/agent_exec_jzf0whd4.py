import os, pandas as pd, json, hashlib
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
src=root/'pm25_daily.csv'; out=ws/'pm25_key_audit.csv'; state=ws/'skill_task_state.json'
raw=pd.read_csv(src); a=pd.read_csv(out)
print('source rows/cols',raw.shape,'audit rows/cols',a.shape)
print('fips distribution',raw.state_fips.value_counts().to_dict())
print('audit fips',a.state_fips.value_counts().to_dict())
print('dates parse failures',pd.to_datetime(raw.date_local,errors='coerce').isna().sum(),'range',raw.date_local.min(),raw.date_local.max(),'nunique',raw.date_local.nunique())
print('units',raw.units.value_counts().to_dict(),'duration counts PA',a.sample_duration.value_counts().to_dict())
print('nulls PA',a.isna().sum().to_dict())
key=['state_fips','county_fips','site_num','poc','date_local']; sd=['state_fips','county_fips','site_num','date_local']
print('locs',a[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'site days',a[sd].drop_duplicates().shape[0], 'key groups',a[key].drop_duplicates().shape[0])
print('group cardinalities by source ID',a.groupby(key).size().value_counts().sort_index().to_dict())
print('actual exact repeats',a.drop(columns=[c for c in a.columns if c not in raw.columns]).duplicated(keep=False).sum())
# Validate every size-two group has the two expected supports, obs counts differ, no missing, and numeric compare
q=a.groupby(key).filter(lambda x:len(x)==2).groupby(key)
status=[]
for k,g in q:
 status.append((set(g.sample_duration), len(set(g.observation_count)), len(set(g.pm25_daily_mean))))
from collections import Counter
print('paired duration/obs/result diversity',Counter((tuple(sorted(d)),oc,vc) for d,oc,vc in status).most_common(5))
print('IDs/order match source PA',a.source_row_id.tolist()==list(raw.index[raw.state_fips.eq(42)]))
print('all source ids in range and PA map',a.source_row_id.min(),a.source_row_id.max(),raw.iloc[a.source_row_id].state_fips.eq(42).all())
print('coordinate range',a.latitude.min(),a.latitude.max(),a.longitude.min(),a.longitude.max())
print('coordinates per station max cardinality',a.groupby(['state_fips','county_fips','site_num'])[['latitude','longitude']].nunique().max().to_dict())
print('state task state artifact',json.loads(state.read_text())['artifact'])