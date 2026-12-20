import pandas as pd, os, numpy as np
f=os.path.join(os.environ['AGENT_DATA_DIR'],'conestoga_gauge_daily_2021.csv'); d=pd.read_csv(f,parse_dates=['date']); q='discharge_cfs'
for start,end in [('2021-08-15','2021-08-25'),('2021-08-28','2021-09-18'),('2021-09-20','2021-09-28'),('2021-10-25','2021-11-03')]:
 x=d[d.date.between(start,end)]; print('\n',start,end); print(x[['date',q]].to_string(index=False))
print('counts', {f'> {t}':int((d[q]>t).sum()) for t in [500,1000,2000,5000]})
print('share Sept flow integral',d.loc[d.date.dt.month==9,q].sum()/d[q].sum())
print('peak multipliers mean median',d[q].max()/d[q].mean(),d[q].max()/d[q].median())
print('mean flow daily volume 122 days cf',d[q].mean()*86400)
