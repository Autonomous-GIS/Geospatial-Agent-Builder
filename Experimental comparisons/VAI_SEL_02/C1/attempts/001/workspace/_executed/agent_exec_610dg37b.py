import pandas as pd,numpy as np,os
w=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); w=w[w.state_fips==53].copy(); w['date']=pd.to_datetime(w.date_local); w['year']=w.date.dt.year; w['priority']=w.sample_duration.map({'1 HOUR':0,'24 HOUR':1,'24-HR BLK AVG':2});w=w.sort_values(['observation_count','priority'],ascending=[False,True]).drop_duplicates(['county_fips','site_num','date','poc'])
sd=w.groupby(['county_fips','site_num','latitude','longitude','date','year'],as_index=False).agg(val=('pm25_daily_mean','mean'),pocs=('poc',lambda x:','.join(map(str,sorted(set(x))))))
s=sd.groupby(['county_fips','site_num','latitude','longitude','year']).agg(n=('date','nunique'),mean=('val','mean')).reset_index();s['cov']=s.apply(lambda r:r.n/(366 if r.year==2024 else 365),axis=1)
p=s.pivot(index=['county_fips','site_num'],columns='year',values=['n','mean','cov']);p.columns=['_'.join(map(str,c)) for c in p.columns]; elig=(p.cov_2023>=.75)&(p.cov_2024>=.75); x=p[elig]; dif=x.mean_2024-x.mean_2023
print('n lower/equal/higher',sum(dif<0),sum(dif==0),sum(dif>0))
print('relative changes mean',((x.mean_2024-x.mean_2023)/x.mean_2023*100).mean(),'pooled station means',((x.mean_2024.mean()-x.mean_2023.mean())/x.mean_2023.mean()*100))
print('avg year means',x.mean_2023.mean(),x.mean_2024.mean(),'absolute diff',dif.mean(),'median',dif.median(),'range',dif.min(),dif.max())
print('site80 values',p.loc[(33,80)].to_dict() if (33,80) in p.index else 'na')
print('exclude site80 delta',dif.drop((33,80)).mean())
print('all 20 paired mean difference', (p.loc[p.mean_2023.notna()&p.mean_2024.notna(),'mean_2024']-p.loc[p.mean_2023.notna()&p.mean_2024.notna(),'mean_2023']).mean())