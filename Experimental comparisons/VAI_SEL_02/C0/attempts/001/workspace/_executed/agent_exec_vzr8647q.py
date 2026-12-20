import os, pandas as pd, numpy as np
from pathlib import Path
inp=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(inp,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
w=df[(df['state_fips']=='53') & (df['sample_duration']=='24-HR BLK AVG')].copy()
w['date']=pd.to_datetime(w['date_local'], errors='raise'); w['year']=w['date'].dt.year
# A site-day is the unit: average distinct POC records at that site/date before annual aggregation.
site_day=(w.groupby(['state_fips','county_fips','site_num','latitude','longitude','date','year'],as_index=False)
          .agg(pm25_daily_mean=('pm25_daily_mean','mean'),source_records=('pm25_daily_mean','size')))
site_year=(site_day.groupby(['state_fips','county_fips','site_num','latitude','longitude','year'])
           .agg(n_days=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),
                max=('pm25_daily_mean','max'),negative_days=('pm25_daily_mean',lambda v:int((v<0).sum())))
           .reset_index())
key=['state_fips','county_fips','site_num','latitude','longitude']
piv=site_year.pivot(index=key,columns='year',values=['n_days','mean','median','max','negative_days'])
# all monitoring locations, unmatched shown with their one available year
rows=[]
for ix, r in piv.iterrows():
    vals={}
    for metric in ['n_days','mean','median','max','negative_days']:
        for yr in (2023,2024):
            vals[f'{metric}_{yr}']=r.get((metric,yr),np.nan)
    m23=vals['mean_2023']; m24=vals['mean_2024']; status='matched' if pd.notna(m23) and pd.notna(m24) else ('2023_only' if pd.notna(m23) else '2024_only')
    rows.append(dict(row_type='station',comparison_status=status,station_id='-'.join([ix[0],ix[1],ix[2]]),
        state_fips=ix[0],county_fips=ix[1],site_num=ix[2],latitude=ix[3],longitude=ix[4],**vals,
        mean_change_2024_minus_2023=(m24-m23 if pd.notna(m23) and pd.notna(m24) else np.nan),
        mean_change_pct=(100*(m24/m23-1) if pd.notna(m23) and pd.notna(m24) and m23!=0 else np.nan)))
matched=piv.dropna(subset=[('mean',2023),('mean',2024)])
mu23=matched[('mean',2023)].mean(); mu24=matched[('mean',2024)].mean()
delta=matched[('mean',2024)]-matched[('mean',2023)]
# summary n of post-POC site-day averages for matched locations
matched_keys=matched.index.to_frame(index=False)
matched_days=site_day.merge(matched_keys,on=key,how='inner')
summary=dict(row_type='summary',comparison_status='matched_stations_equal_weight',station_id='ALL_MATCHED',state_fips='53',county_fips='',site_num='',latitude=np.nan,longitude=np.nan,
 n_days_2023=int(matched[('n_days',2023)].sum()),n_days_2024=int(matched[('n_days',2024)].sum()),
 mean_2023=mu23,mean_2024=mu24,median_2023=np.nan,median_2024=np.nan,
 max_2023=np.nan,max_2024=np.nan,
 negative_days_2023=int(matched[('negative_days',2023)].sum()),negative_days_2024=int(matched[('negative_days',2024)].sum()),
 mean_change_2024_minus_2023=mu24-mu23,mean_change_pct=100*(mu24/mu23-1),
 )
rows.append(summary)
outdf=pd.DataFrame(rows)
cols=['row_type','comparison_status','station_id','state_fips','county_fips','site_num','latitude','longitude',
'n_days_2023','n_days_2024','mean_2023','mean_2024','median_2023','median_2024','max_2023','max_2024',
'negative_days_2023','negative_days_2024','mean_change_2024_minus_2023','mean_change_pct']
outdf=outdf[cols]
fn=out/'wa_pm25_year_comparison.csv'; outdf.to_csv(fn,index=False,float_format='%.6f')
print(fn, outdf.shape)
print('summary',outdf.iloc[-1].to_dict())
print('status counts',outdf.iloc[:-1].comparison_status.value_counts().to_dict(), 'paired decreases',int((delta<0).sum()),'paired median delta',float(delta.median()),'paired avg delta',float(delta.mean()))
print('matched year days',matched[('n_days',2023)].sum(),matched[('n_days',2024)].sum(),'negative',matched[('negative_days',2023)].sum(),matched[('negative_days',2024)].sum())