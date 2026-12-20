import os,pathlib,pandas as pd,numpy as np,json
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'pm25_daily.csv'); d=d[(d.state_fips==53)&(d.date_local.str.startswith('2024'))].copy(); d['date']=pd.to_datetime(d.date_local)
exp=d[d.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
# priority resolve duplicate channel-day observations
exp['priority']=exp.sample_duration.map({'24-HR BLK AVG':2,'24 HOUR':1})
exp=exp.sort_values('priority').drop_duplicates(['state_fips','county_fips','site_num','poc','date'],keep='last')
# site-day mean across distinct POCs; per-site annual means, equal-weight physical sites
site_day=exp.groupby(['county_fips','site_num','date'],as_index=False).pm25_daily_mean.mean()
site_year=site_day.groupby(['county_fips','site_num']).agg(site_mean=('pm25_daily_mean','mean'),site_days=('date','nunique')).reset_index()
county_typ=site_year.groupby('county_fips').agg(typ=('site_mean','mean'),sites=('site_num','nunique'),site_days_total=('site_days','sum'),min_site_days=('site_days','min'),max_site_days=('site_days','max')).reset_index()
maxi=exp.groupby('county_fips').pm25_daily_mean.max().rename('max_daily').reset_index()
res=maxi.merge(county_typ,on='county_fips'); res['r_extreme']=res.max_daily.rank(method='min',ascending=False).astype(int); res['r_typ']=res.typ.rank(method='min',ascending=False).astype(int); res['rank_shift']=res.r_extreme-res.r_typ
geo=json.load(open(base/'counties.geojson')); names={int(ft['properties']['COUNTYFP']):ft['properties']['NAME'] for ft in geo['features'] if ft['properties']['STATEFP']=='53'}
res['county_name']=res.county_fips.map(names)
print(res.sort_values('r_extreme').to_string(index=False))
print('Spearman',res.r_extreme.corr(res.r_typ,method='spearman'),'kendall',res.r_extreme.corr(res.r_typ,method='kendall'))
# maximum date/site/poc
idx=exp.groupby('county_fips').pm25_daily_mean.idxmax(); print(exp.loc[idx,['county_fips','site_num','poc','date_local','pm25_daily_mean']].sort_values('pm25_daily_mean',ascending=False).to_string(index=False))
# county average pooled site-days vs equal site and full support counts
pool=site_day.groupby('county_fips').pm25_daily_mean.mean().rename('pool').reset_index(); res=res.merge(pool,on='county_fips'); res['r_pool']=res.pool.rank(method='min',ascending=False).astype(int)
print('pooled rankings',res.sort_values('r_pool')[['county_name','typ','pool','r_typ','r_pool']].to_string(index=False))
print('support n county')
print(res[['county_name','sites','site_days_total','min_site_days','max_site_days']].sort_values('county_name').to_string(index=False))
