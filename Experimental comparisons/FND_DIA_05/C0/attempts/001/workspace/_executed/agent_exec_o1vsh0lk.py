import pandas as pd, json, os, numpy as np
root=os.environ['AGENT_DATA_DIR']; x=pd.read_csv(root+'/pm25_daily.csv'); geo=json.load(open(root+'/counties.geojson'))
props=[f['properties'] for f in geo['features'] if f['properties']['STATEFP']=='53']; print(len(props), [(a['COUNTYFP'],a['NAME']) for a in props])
w=x[(x.state_fips==53)&(x.date_local.str.startswith('2024'))&(x.sample_duration=='24-HR BLK AVG')].copy()
w['site']=w.county_fips.astype(str).str.zfill(3)+'-'+w.site_num.astype(str)
sd=w.groupby(['county_fips','site','date_local'],as_index=False).pm25_daily_mean.mean()
site=sd.groupby(['county_fips','site']).pm25_daily_mean.agg(['mean','count']).reset_index()
county=site.groupby('county_fips').agg(typ=('mean','mean'),sites=('site','nunique'), site_days=('count','sum')).reset_index()
extreme=sd.groupby('county_fips').pm25_daily_mean.max().rename('maxday').reset_index()
county=county.merge(extreme,on='county_fips')
county['rank_typ']=county.typ.rank(method='min',ascending=False).astype(int); county['rank_ext']=county.maxday.rank(method='min',ascending=False).astype(int); county['rank_diff']=county.rank_ext-county.rank_typ
county['days']=sd.groupby('county_fips').date_local.nunique().values
county['name']=county.county_fips.map({int(a['COUNTYFP']):a['NAME'] for a in props})
print(county.sort_values('rank_typ').to_string(index=False))
print('spearman',county[['rank_ext','rank_typ']].corr(method='spearman').iloc[0,1], 'pearson vals',county[['typ','maxday']].corr().iloc[0,1])
print('top extremes',county.sort_values('rank_ext').head(5)[['name','rank_typ','rank_ext','rank_diff']].to_string(index=False))
print('top typical',county.sort_values('rank_typ').head(5)[['name','rank_typ','rank_ext','rank_diff']].to_string(index=False))
print('mean site mean vs pooled')
