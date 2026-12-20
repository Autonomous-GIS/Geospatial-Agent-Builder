import pandas as pd, numpy as np, os
from scipy.stats import pearsonr,spearmanr
D=os.environ['AGENT_DATA_DIR']; acs=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'state':str,'county':str,'GEOID':str})
acs['county']=acs.county.str.zfill(3)
agg=acs.groupby('county').agg(acs_tract_count=('GEOID','nunique'),acs_population_sum=('total_population_est','sum'),poverty_universe_est=('poverty_universe_est','sum'),below_poverty_est=('below_poverty_est','sum')).reset_index()
agg['poverty_rate_pct']=100*agg.below_poverty_est/agg.poverty_universe_est.replace(0,np.nan)
pm=pd.read_csv(os.path.join(D,'pm25_daily.csv'),dtype={'state_fips':int,'county_fips':int})
x=pm[(pm.state_fips==12)&pm.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
x['county']=x.county_fips.map(lambda x:f'{x:03d}'); x['year']=pd.to_datetime(x.date_local).dt.year
# collapse concurrent daily records per monitor site and date
site_day=x.groupby(['county','site_num','date_local','year'],as_index=False).pm25_daily_mean.mean()
site_year=site_day.groupby(['county','site_num','year'],as_index=False).pm25_daily_mean.mean().rename(columns={'pm25_daily_mean':'site_year_mean'})
county_year=site_year.groupby(['county','year'],as_index=False).site_year_mean.mean().rename(columns={'site_year_mean':'pm25_county_mean'})
print('counties/year',county_year.groupby('year').size().to_dict())
print('stats',site_day.groupby('county').agg(days=('date_local','nunique'), site_days=('date_local','size'),sites=('site_num','nunique')).describe().to_string())
# pooled site means county equal-site weighted
sitepooled=site_day.groupby(['county','site_num'],as_index=False).pm25_daily_mean.mean()
pooled=sitepooled.groupby('county').pm25_daily_mean.mean().rename('pm25_pooled')
# combine merged county-year means average annual values that exist
wide=county_year.pivot(index='county',columns='year',values='pm25_county_mean')
wide['pm25_23_24_equal_year']=wide[[2023,2024]].mean(axis=1)
q=agg.set_index('county').join(wide).join(pooled).dropna(subset=['pm25_pooled'])
for col in ['pm25_pooled','pm25_23_24_equal_year']:
 print(col,'pearson',pearsonr(q[col],q.poverty_rate_pct),'spearman',spearmanr(q[col],q.poverty_rate_pct))
print(q[['poverty_rate_pct','pm25_pooled',2023,2024,'pm25_23_24_equal_year']].sort_values('poverty_rate_pct').round(2).to_string())
# sensitivity rows pooled daily all sites weighted vs site-equal
countyday=site_day.groupby('county').pm25_daily_mean.mean()
for col,ser in [('daily_weighted',countyday)]:
 z=agg.set_index('county').join(ser.rename(col)).dropna()
 print(col,pearsonr(z[col],z.poverty_rate_pct),spearmanr(z[col],z.poverty_rate_pct))
# block avg only
