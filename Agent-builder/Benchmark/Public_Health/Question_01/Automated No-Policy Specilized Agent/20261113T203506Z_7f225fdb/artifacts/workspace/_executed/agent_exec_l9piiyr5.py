import os, pandas as pd, numpy as np, json, re
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(d/'places_nyc_tracts.csv')
# normalize variables
x=df.copy(); x['prev']=pd.to_numeric(x.casthma_crudeprev); x['lo']=x.casthma_crude95ci.str.extract(r'\(\s*([\d.]+)')[0].astype(float); x['hi']=x.casthma_crude95ci.str.extract(r',\s*([\d.]+)')[0].astype(float)
x[['lon','lat']]=x.geolocation.str.extract(r'POINT \(([-\d.]+) ([-\d.]+)\)').astype(float)
x=x.sort_values(['prev','tractfips'],ascending=[False,True]).reset_index(drop=True); x['rank']=np.arange(1,len(x)+1)
for p in [0.01,0.05,0.10]:
 n=int(np.ceil(len(x)*p)); z=x.iloc[:n]; print(f'top{p}: n={n}, rank cutoff={z.prev.min()}, borough=',z.countyname.value_counts().to_dict(), 'range',z.prev.max(),z.prev.min())
print('>=14.6',len(x[x.prev>=14.6]), x[x.prev>=14.6].countyname.value_counts().to_dict())
print('top 10 rows')
print(x.head(10)[['rank','countyname','tractfips','prev','casthma_crude95ci','lat','lon','totalpop18plus']].to_string(index=False))
print('\nboroughs')
print(x.groupby('countyname').agg(tracts=('tractfips','size'),mean=('prev','mean'),median=('prev','median'),p90=('prev',lambda s:s.quantile(.9)),max=('prev','max'),n_top10pct=('rank',lambda r:(r<=int(np.ceil(len(x)*.1))).sum()),n_top5pct=('rank',lambda r:(r<=int(np.ceil(len(x)*.05))).sum())).sort_values('mean',ascending=False).round(2).to_string())
