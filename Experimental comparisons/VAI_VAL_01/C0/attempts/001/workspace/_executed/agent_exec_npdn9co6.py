import pandas as pd, numpy as np, os
from scipy.stats import pearsonr,spearmanr
D=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'county':str}); acs['county']=acs.county.str.zfill(3)
a=acs.groupby('county').agg(univ=('poverty_universe_est','sum'),below=('below_poverty_est','sum')); a['poverty_rate_pct']=a.below/a.univ*100
pm=pd.read_csv(os.path.join(D,'pm25_daily.csv')); x=pm[(pm.state_fips==12)&pm.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy(); x['county']=x.county_fips.map(lambda z:f'{z:03d}'); x['year']=pd.to_datetime(x.date_local).dt.year
sd=x.groupby(['county','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
sy=sd.groupby(['county','site_num','year'],as_index=False).pm25_daily_mean.mean(); cy=sy.groupby(['county','year'],as_index=False).pm25_daily_mean.mean()
for yr in [2023,2024]:
 z=cy[cy.year==yr].set_index('county').join(a).dropna()
 print(yr,len(z),z['pm25_daily_mean'].min(),z['pm25_daily_mean'].max(),pearsonr(z.pm25_daily_mean,z.poverty_rate_pct),spearmanr(z.pm25_daily_mean,z.poverty_rate_pct))
# whether 2024 comparison rate outlier etc and poverty means
print('monitors',sd.groupby('county').site_num.nunique().sum(),'county sites',sd.groupby('county').site_num.nunique().describe().to_dict())
print('annual count days by county',sd.groupby(['county','year']).date_local.nunique().describe().to_dict())
