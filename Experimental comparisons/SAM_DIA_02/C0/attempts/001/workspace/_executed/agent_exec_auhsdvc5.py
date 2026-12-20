# Rebuild from saved inputs cleanly and enforce 24-hour duration on eligibility.
import os, math
from pathlib import Path
import pandas as pd
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'pm25_daily.csv'); df=df[df.state_fips.eq(42)].copy()
df['date_local']=pd.to_datetime(df.date_local,errors='coerce'); df=df[df.date_local.dt.year.isin([2023,2024]) & df.pm25_daily_mean.notna()].copy(); df['year']=df.date_local.dt.year
keys=['state_fips','county_fips','site_num','poc','sample_duration']
y=df.groupby(keys+['year']).agg(valid_days=('date_local','nunique'),records=('pm25_daily_mean','size'),annual_mean=('pm25_daily_mean','mean'),first_date=('date_local','min'),last_date=('date_local','max')).reset_index()
streams=df[keys].drop_duplicates(); idx=pd.MultiIndex.from_frame(streams)
wide=y.pivot(index=keys,columns='year',values='valid_days').reindex(idx)
for yr in (2023,2024):
 if yr not in wide: wide[yr]=0
wide=wide[[2023,2024]].fillna(0).astype(int)
thresholds={2023:math.ceil(.75*365),2024:math.ceil(.75*366)}
coverage=streams.copy()
coverage['days_2023']=[wide.loc[tuple(r),2023] for r in coverage[keys].itertuples(index=False,name=None)]
coverage['days_2024']=[wide.loc[tuple(r),2024] for r in coverage[keys].itertuples(index=False,name=None)]
coverage['calendar_days_2023']=365;coverage['calendar_days_2024']=366
coverage['coverage_pct_2023']=(coverage.days_2023/365*100).round(2);coverage['coverage_pct_2024']=(coverage.days_2024/366*100).round(2)
coverage['site_id']=coverage.apply(lambda r:f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
coverage['monitor_id']=coverage.apply(lambda r:f"{r.site_id}-POC{int(r.poc):02d}",axis=1)
coverage['eligible']=(coverage.sample_duration.isin(['24-HR BLK AVG','24 HOUR']) & (coverage.days_2023>=thresholds[2023]) & (coverage.days_2024>=thresholds[2024]))
def reason(r):
 if r.sample_duration not in ['24-HR BLK AVG','24 HOUR']:
  return 'Excluded: 1 HOUR records are subdaily measurements, not comparable 24-hour daily means.'
 if r.days_2023==0 or r.days_2024==0:return 'Excluded: no recorded days in one or both comparison years.'
 if r.days_2023<thresholds[2023] or r.days_2024<thresholds[2024]:return 'Excluded: below 75% calendar-day completeness in at least one year.'
 return 'Included: same 24-hour sampling-duration stream meets >=75% completeness in both years.'
coverage['decision_reason']=coverage.apply(reason,axis=1)
coverage=coverage[['site_id','monitor_id','state_fips','county_fips','site_num','poc','sample_duration','days_2023','calendar_days_2023','coverage_pct_2023','days_2024','calendar_days_2024','coverage_pct_2024','eligible','decision_reason']].sort_values(['county_fips','site_num','poc','sample_duration'])
means=y.pivot(index=keys,columns='year',values='annual_mean')
meta=df.groupby(keys,as_index=False).agg(latitude=('latitude','first'),longitude=('longitude','first'),units=('units','first')).set_index(keys)
rows=[]
for _,r in coverage[coverage.eligible].iterrows():
 k=(int(r.state_fips),int(r.county_fips),int(r.site_num),int(r.poc),r.sample_duration)
 m23=float(means.loc[k,2023]);m24=float(means.loc[k,2024]); z=meta.loc[k]
 rows.append(dict(site_id=r.site_id,monitor_id=r.monitor_id,state_fips=int(r.state_fips),county_fips=int(r.county_fips),site_num=int(r.site_num),poc=int(r.poc),sample_duration=r.sample_duration,latitude=z.latitude,longitude=z.longitude,units=z.units,valid_days_2023=int(r.days_2023),annual_mean_2023=m23,valid_days_2024=int(r.days_2024),annual_mean_2024=m24,change_2024_minus_2023=m24-m23,percent_change=(100*(m24-m23)/m23 if m23 else None),coverage_pct_2023=r.coverage_pct_2023,coverage_pct_2024=r.coverage_pct_2024))
c=pd.DataFrame(rows)
for col in ['annual_mean_2023','annual_mean_2024','change_2024_minus_2023','percent_change']:c[col]=c[col].round(4)
for col in ['latitude','longitude']:c[col]=c[col].round(6)
c=c.sort_values(['county_fips','site_num','poc','sample_duration'])
c.to_csv(out/'pa_monitor_comparison.csv',index=False);coverage.to_csv(out/'site_coverage.csv',index=False)
print(len(c),c.site_id.nunique(),coverage.eligible.sum(),coverage.groupby(['sample_duration','eligible']).size().to_dict())