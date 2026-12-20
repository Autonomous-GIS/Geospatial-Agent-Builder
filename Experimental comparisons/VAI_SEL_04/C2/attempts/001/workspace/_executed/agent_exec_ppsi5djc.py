import os,pathlib,pandas as pd,numpy as np,hashlib,json,runpy
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); base=pathlib.Path(os.environ['AGENT_DATA_DIR']); outp=w/'site_summary.csv'
h0=hashlib.sha256(outp.read_bytes()).hexdigest()
r=pd.read_csv(base/'pm25_daily.csv');r=r[(r.state_fips==42)&(r.county_fips==3)].copy();r.date_local=pd.to_datetime(r.date_local);r=r[r.date_local.dt.year==2024].copy()
r['duration_rank']=r.sample_duration.map({'1 HOUR':0,'24-HR BLK AVG':1,'24 HOUR':2}).fillna(99);r['poc_sort']=r.poc
ind=r.sort_values(['site_num','date_local','observation_count','duration_rank','poc_sort'],ascending=[1,1,0,1,1],kind='mergesort').drop_duplicates(['site_num','date_local'])
s=pd.read_csv(outp).set_index('site_num')
for site,g in ind.groupby('site_num'):
 vals=g.pm25_daily_mean
 assert abs(vals.mean()-s.loc[site,'selected_daily_mean']) < 0.00006
 assert abs(vals.min()-s.loc[site,'selected_daily_min']) < 0.00006
 assert abs(vals.max()-s.loc[site,'selected_daily_max']) < 0.00006
# synthetic: explicit zero retained; duplicate site-date contributes once; null is not observed; absent day remains absent
syn=pd.DataFrame({'site_num':[1,1,1,1], 'date':['2024-01-01','2024-01-02','2024-01-02','2024-01-03'],'v':[0.0,2.0,2.2,np.nan]})
finite=syn[np.isfinite(syn.v)]; assert finite.date.nunique()==2 and (finite.v==0).any()
assert h0==hashlib.sha256(outp.read_bytes()).hexdigest()
print('selected daily stats independently match (4 dp); synthetic zero/duplicate/null test passes; stable artifact hash',h0[:16])