import pandas as pd, numpy as np, os, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'conestoga_gauge_daily_2021.csv',parse_dates=['datetime']).sort_values('datetime')
q=df.discharge_cfs
for t in [500,1000,2000,3000]: print('q>',t,(q>t).sum(),'days',round((q>t).sum()/len(q)*100,1),'dates',','.join(df.loc[q>t,'datetime'].dt.strftime('%b %d')))
print('positive change major rising day')
print(df.assign(delta=q.diff()).nlargest(12,'delta')[['datetime','discharge_cfs','delta']].to_string(index=False))
print('month summary')
print(df.groupby(df.datetime.dt.strftime('%b')).discharge_cfs.agg(['count','mean','median','max']).to_string())
print('peak ratios',q.max()/q.median(),q.max()/q.mean()); print('top share',q.nlargest(3).sum()/q.sum()); print('August max',df[df.datetime.dt.month==8].discharge_cfs.max())
# event groups >1000 values separated <=2 days? list runs consecutive >1000
mask=q>1000; groups=[]; cur=[]
for i,flag in enumerate(mask):
 if flag: cur.append(i)
 elif cur: groups.append(cur); cur=[]
if cur:groups.append(cur)
print('runs q>1000',[(df.datetime.iloc[x[0]].date().isoformat(),df.datetime.iloc[x[-1]].date().isoformat(),len(x),int(q.iloc[x].max())) for x in groups])
