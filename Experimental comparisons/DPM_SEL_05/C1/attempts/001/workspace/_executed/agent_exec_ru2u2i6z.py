import pandas as pd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p,dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'}); x=d[(d.state_fips=='42') & d.date_local.str.startswith('2024')].copy();
k=['state_fips','county_fips','site_num','poc','date_local']
# count by duration in repeated keys
w=x.pivot_table(index=k,columns='sample_duration',values='pm25_daily_mean',aggfunc='count',fill_value=0)
print(w.gt(0).sum(axis=1).value_counts().to_dict()); print('duration combos',w.gt(0).groupby(list(w.gt(0).columns)).size().to_string())
for a,b in [('1 HOUR','24-HR BLK AVG'),('24 HOUR','24-HR BLK AVG'),('1 HOUR','24 HOUR')]:
 if a in w and b in w:
  q=x[x.sample_duration.isin([a,b])].pivot_table(index=k,columns='sample_duration',values='pm25_daily_mean',aggfunc='first').dropna(subset=[a,b]); diff=(q[a]-q[b]).abs(); print(a,b,'pairs',len(q),'maxdiff',diff.max(),'median',diff.median(),'within.2',int((diff<=.2).sum()))
print('daily row key incl duration dup',x.duplicated(k+['sample_duration']).sum())
print('counts by duration and obs count',x.groupby(['sample_duration','observation_count']).size().to_dict())
