import pandas as pd, os, numpy as np
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
p=D[(D.state_fips==42)&(D.sample_duration=='24-HR BLK AVG')].copy(); p['date']=pd.to_datetime(p.date_local); p['year']=p.date.dt.year
site=['state_fips','county_fips','site_num']
# station day average across POCs
sd=p.groupby(site+['year','date'],as_index=False).agg(value=('pm25_daily_mean','mean'),pocs=('poc','nunique'))
sumry=sd.groupby(site+['year']).agg(days=('date','nunique'),mean=('value','mean'),median=('value','median'),max=('value','max')).reset_index()
piv=sumry.pivot(index=site,columns='year',values=['days','mean','median','max'])
print('station counts both',sum((piv[('days',2023)]>0)&(piv[('days',2024)]>0)), 'all',len(piv))
for thresh in [300,180,1]:
 valid=(piv[('days',2023)]>=thresh)&(piv[('days',2024)]>=thresh)
 diff=piv.loc[valid,('mean',2024)]-piv.loc[valid,('mean',2023)]
 print('threshold',thresh,'n',len(diff),'site avg means',piv.loc[valid,('mean',2023)].mean(),piv.loc[valid,('mean',2024)].mean(),'avg diff',diff.mean(),'median diff',diff.median(),'median %', (100*diff/piv.loc[valid,('mean',2023)]).median())
# site-year counts
for yr in [2023,2024]:
 vals=sd[sd.year.eq(yr)].groupby(site).agg(days=('date','nunique'),mean=('value','mean'))
 print(yr, 'n station',len(vals),'days stats',vals.days.describe().to_dict())
# from exact common dates compare date/site equal? annual site means all days.
print('no matched station',piv[piv[('days',2023)].isna() | piv[('days',2024)].isna()][('days',)].to_string())
print('annual overall station day pooled means',sd.groupby('year').value.agg(['count','mean','median']).to_string())