import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p,dtype=str); d=d[d.state_fips.str.zfill(2)=='42'].copy(); d['date']=pd.to_datetime(d.date_local,errors='coerce'); d['year']=d.date.dt.year; d['value']=pd.to_numeric(d.pm25_daily_mean,errors='coerce')
print('null values',d.value.isna().sum(),'negative', (d.value<0).sum(),'max',d.value.max(),'quantiles',d.value.quantile([0,.01,.5,.99,1]).to_dict())
print('units',d.units.value_counts().to_dict(), 'obs count',d.observation_count.value_counts().head().to_dict())
print('null coords',d[['latitude','longitude']].isna().sum().to_dict())
print('coords site variability',d.groupby(['county_fips','site_num'])[['latitude','longitude']].nunique().max().to_dict())
print('qualified types')
q=d[d.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]
poc=q.groupby(['county_fips','site_num','poc','year']).date_local.nunique().unstack(fill_value=0).reset_index()
for yr in [2023,2024]:
 if yr not in poc: poc[yr]=0
sel=poc[(poc[2023]>=274)&(poc[2024]>=275)]
print(q.merge(sel[['county_fips','site_num','poc']],on=['county_fips','site_num','poc']).groupby(['sample_duration','year']).size().to_dict())
print('qualified poc site-duration detail maybe 69')
print(q[(q.county_fips=='069')&(q.site_num=='2006')].groupby(['poc','sample_duration','year']).date_local.nunique().to_string())
# means by annual site if qualifying pocs, paired coverage and quarter minimum
