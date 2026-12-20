import pandas as pd, pathlib, os, numpy as np, json
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); D=D[D.state_fips.eq(42)].copy(); D['dt']=pd.to_datetime(D.date_local); D['year']=D.dt.dt.year
# cadence per monitor duration year
keys=['county_fips','site_num','poc','sample_duration']
rows=[]
for k,g in D.groupby(keys):
 for y,gy in g.groupby('year'):
  dates=gy.dt.drop_duplicates().sort_values()
  gaps=dates.diff().dt.days.dropna()
  mode=int(gaps.mode().min()) if len(gaps) else None
  rows.append((*k,y,len(dates),dates.dt.month.nunique(),dates.min().date().isoformat(),dates.max().date().isoformat(),mode))
cad=pd.DataFrame(rows,columns=keys+['year','n','months','start','end','cadence'])
p=cad.pivot(index=keys,columns='year',values=['n','months','cadence']).fillna(0)
# determine screen
both=p[('n',2023)].gt(0)&p[('n',2024)].gt(0)
items=[]
for idx,r in p[both].iterrows():
  ycad=[int(r[('cadence',y)]) for y in [2023,2024]]
  expected=[int(np.ceil((365+(y==2024))/ycad[i])) if ycad[i]>0 else 0 for i,y in enumerate([2023,2024])]
  cov=[r[('n',y)]/expected[i] for i,y in enumerate([2023,2024])]
  ok=(ycad[0]==ycad[1] and min(cov)>=.8 and min(r[('months',2023)],r[('months',2024)])==12)
  items.append((*idx,ycad[0],ycad[1],expected[0],expected[1],cov[0],cov[1],ok))
a=pd.DataFrame(items,columns=keys+['cad23','cad24','exp23','exp24','freq_cov23','freq_cov24','ok'])
print('common strata',len(a),'qualifying',a.ok.sum(),'site unique',a[a.ok][['county_fips','site_num']].drop_duplicates().shape[0])
print('qual by duration',a.groupby('sample_duration').ok.agg(['sum','count']))
print('qual site+POCs')
print(a[a.ok][keys+['cad23','freq_cov23','freq_cov24']].to_string(index=False))
print('exclude statuses')
print(a[~a.ok].groupby(['sample_duration','cad23','cad24']).size().to_string())
