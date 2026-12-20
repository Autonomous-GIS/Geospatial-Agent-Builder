import os,pathlib,pandas as pd,numpy as np
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); w=D[(D.state_fips==53)&D.date_local.str.startswith('2024')].copy(); w['date']=pd.to_datetime(w.date_local)
def metrics(x):
 x=x.copy(); x['priority']=x.sample_duration.map({'1 HOUR':1,'24 HOUR':2,'24-HR BLK AVG':3})
 x=x.sort_values('priority').drop_duplicates(['county_fips','site_num','poc','date'],keep='last')
 sd=x.groupby(['county_fips','site_num','date'],as_index=False).pm25_daily_mean.mean()
 sy=sd.groupby(['county_fips','site_num']).agg(site_mean=('pm25_daily_mean','mean'),site_days=('date','nunique')).reset_index()
 ct=sy.groupby('county_fips').site_mean.mean().rename('typ').reset_index(); ct['rtyp']=ct.typ.rank(ascending=False,method='min')
 ex=x.groupby('county_fips').pm25_daily_mean.max().rename('ext').reset_index(); ex['rext']=ex.ext.rank(ascending=False,method='min')
 return ct.merge(ex,on='county_fips')
prim=metrics(w[w.sample_duration!='1 HOUR']); canonical=metrics(w); onlyhr=metrics(w[w.sample_duration=='1 HOUR']);
print('canonical versus primary')
print(prim.merge(canonical,on='county_fips',suffixes=('_p','_c')).sort_values('rtyp_p').to_string(index=False))
print('1H only')
print(onlyhr.sort_values('rtyp').to_string(index=False))
print('PEARSON extreme & typical',prim.ext.corr(prim.typ,method='spearman'))
# outlier site means and max fraction counties
