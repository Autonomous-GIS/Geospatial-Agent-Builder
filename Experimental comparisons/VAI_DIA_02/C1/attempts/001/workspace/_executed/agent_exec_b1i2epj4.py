import os, pandas as pd, numpy as np
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
raw=pd.read_csv(root/'pm25_daily.csv')
pa=raw[raw.state_fips.eq(42)].copy()
pa['date']=pd.to_datetime(pa.date_local, errors='coerce')
pa['year']=pa.date.dt.year
base=pa[pa.sample_duration.eq('24-HR BLK AVG')].copy()
site=['state_fips','county_fips','site_num']
# A site-day value averages the reported POC values at that station and date, avoiding over-weighting a station-day just because it has multiple POCs.
sd=(base.groupby(site+['date','year'],as_index=False)
    .agg(site_day_pm25=('pm25_daily_mean','mean'), pocs_that_day=('poc','nunique')))
rows=[]
for _, s in pa[site+['latitude','longitude']].drop_duplicates().groupby(site,as_index=False):
    pass
coords=pa.groupby(site,as_index=False).agg(latitude=('latitude','first'),longitude=('longitude','first'))
for _, c in coords.iterrows():
    ident={k:int(c[k]) for k in site}
    r={'state_fips':ident['state_fips'],'county_fips':ident['county_fips'],'site_num':ident['site_num'],'latitude':c.latitude,'longitude':c.longitude,
       'aggregation':'24-HR BLK AVG; station-day mean across POCs; annual mean across observed days'}
    per_year=[]
    for yr in [2023,2024]:
        sub=sd[(sd.year.eq(yr)) & (sd.state_fips.eq(ident['state_fips'])) & (sd.county_fips.eq(ident['county_fips'])) & (sd.site_num.eq(ident['site_num']))]
        dur=base[(base.year.eq(yr)) & (base.state_fips.eq(ident['state_fips'])) & (base.county_fips.eq(ident['county_fips'])) & (base.site_num.eq(ident['site_num']))]
        days=sub.date.nunique()
        expected=365 if yr==2023 else 366
        r[f'{yr}_days_observed']=days
        r[f'{yr}_coverage_pct']=round(days/expected*100,2)
        r[f'{yr}_months_present']=sub.date.dt.month.nunique()
        r[f'{yr}_poc_count']=dur.poc.nunique()
        r[f'{yr}_source_rows']=len(dur)
        r[f'{yr}_mean_ug_m3']=sub.site_day_pm25.mean() if days else np.nan
        r[f'{yr}_median_ug_m3']=sub.site_day_pm25.median() if days else np.nan
        r[f'{yr}_max_site_day_ug_m3']=sub.site_day_pm25.max() if days else np.nan
        r[f'{yr}_mean_excluding_june_ug_m3']=sub.loc[sub.date.dt.month.ne(6),'site_day_pm25'].mean()
        per_year.append(sub)
    a=r['2023_mean_ug_m3']; b=r['2024_mean_ug_m3']
    r['change_2024_minus_2023_ug_m3']=b-a
    r['change_pct_vs_2023']=((b/a-1)*100) if a not in [0,None] and pd.notna(a) else np.nan
    aex=r['2023_mean_excluding_june_ug_m3']
    r['change_2024_vs_2023_ex_june_ug_m3']=b-aex
    r['change_pct_vs_2023_ex_june']=((b/aex-1)*100) if aex not in [0,None] and pd.notna(aex) else np.nan
    r['at_least_300_days_each_year']=r['2023_days_observed']>=300 and r['2024_days_observed']>=300
    rows.append(r)
outdf=pd.DataFrame(rows).sort_values(['county_fips','site_num'])
path=out/'pa_pm25_review.csv'; outdf.to_csv(path,index=False,float_format='%.4f')
# Calculate summary to populate report
panel=outdf[outdf.at_least_300_days_each_year]
print('csv rows',len(outdf),'panel',len(panel),'panel means',panel['2023_mean_ug_m3'].mean(),panel['2024_mean_ug_m3'].mean(),'change pct',100*(panel['2024_mean_ug_m3'].mean()/panel['2023_mean_ug_m3'].mean()-1))
print('panel excluding June',panel['2023_mean_excluding_june_ug_m3'].mean(),panel['2024_mean_ug_m3'].mean(),100*(panel['2024_mean_ug_m3'].mean()/panel['2023_mean_excluding_june_ug_m3'].mean()-1))
# Exact POC channel panel, >=300 valid days each year
q=base.groupby(site+['poc','year'],as_index=False).agg(days=('date','nunique'),mean=('pm25_daily_mean','mean'))
pv=q.pivot(index=site+['poc'],columns='year',values=['days','mean'])
mask=(pv['days'][2023]>=300)&(pv['days'][2024]>=300)
print('exact poc panel n',int(mask.sum()),'means',pv.loc[mask,('mean',2023)].mean(),pv.loc[mask,('mean',2024)].mean(),'pct',100*(pv.loc[mask,('mean',2024)].mean()/pv.loc[mask,('mean',2023)].mean()-1))
print('pa records',len(pa),pa.groupby('year').size().to_dict(),'duration',pa.groupby(['year','sample_duration']).size().to_dict())
print('site counts rows',len(outdf),'missing any',outdf.isna().sum().to_dict())