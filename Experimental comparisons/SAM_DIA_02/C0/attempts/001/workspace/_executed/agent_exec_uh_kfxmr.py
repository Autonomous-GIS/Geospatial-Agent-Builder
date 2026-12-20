from pathlib import Path
import os, math
import pandas as pd
from datetime import date
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(root/'pm25_daily.csv')
df=df[df['state_fips'].eq(42)].copy()
df['date_local']=pd.to_datetime(df['date_local'], errors='coerce')
df=df[df['date_local'].dt.year.isin([2023,2024])].copy()
df['year']=df['date_local'].dt.year
# Ensure concentration field valid and output only requested reporting years.
df=df[df['pm25_daily_mean'].notna()].copy()
keys=['state_fips','county_fips','site_num','poc','sample_duration']
# dates are unique within stream in source. Calculate stream/year summaries.
y=df.groupby(keys+['year'], dropna=False).agg(
    valid_days=('date_local','nunique'), records=('pm25_daily_mean','size'),
    annual_mean=('pm25_daily_mean','mean'), first_date=('date_local','min'), last_date=('date_local','max'),
    latitude=('latitude','first'), longitude=('longitude','first'), units=('units','first')
).reset_index()
# full stream universe, preserve zero counts for years absent
streams=df[keys].drop_duplicates()
idx=pd.MultiIndex.from_frame(streams)
wide=y.pivot(index=keys,columns='year',values='valid_days').reindex(idx)
for yr in (2023,2024):
    if yr not in wide.columns: wide[yr]=0
wide=wide[[2023,2024]].fillna(0).astype(int)
# 75% calendar-day completeness in both years; exact daily-mean durations only.
thresholds={2023:math.ceil(.75*365),2024:math.ceil(.75*366)}
comp={(k[0],k[1],k[2],k[3],k[4]): (wide.loc[k,2023]>=thresholds[2023] and wide.loc[k,2024]>=thresholds[2024]) for k in wide.index}
coverage=streams.copy()
coverage['days_2023']=[int(wide.loc[tuple(r),2023]) for r in coverage[keys].itertuples(index=False,name=None)]
coverage['days_2024']=[int(wide.loc[tuple(r),2024]) for r in coverage[keys].itertuples(index=False,name=None)]
coverage['calendar_days_2023']=365; coverage['calendar_days_2024']=366
coverage['coverage_pct_2023']=(100*coverage.days_2023/365).round(2)
coverage['coverage_pct_2024']=(100*coverage.days_2024/366).round(2)
coverage['eligible']=[bool(comp[tuple(r)]) for r in coverage[keys].itertuples(index=False,name=None)]
def reason(r):
    if r.sample_duration not in ('24-HR BLK AVG','24 HOUR'):
        return 'Excluded: not a 24-hour concentration (1 HOUR records are not comparable daily means).'
    if r.days_2023==0 or r.days_2024==0:
        return 'Excluded: no recorded days in one or both comparison years.'
    if r.days_2023<thresholds[2023] or r.days_2024<thresholds[2024]:
        return 'Excluded: below 75% calendar-day completeness in at least one year.'
    return 'Included: same 24-hour sampling-duration stream meets >=75% completeness in both years.'
coverage['decision_reason']=coverage.apply(reason,axis=1)
# attach site IDs; FIPS component formatting to create unambiguous EPA-style site key
coverage['site_id']=coverage.apply(lambda r:f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
coverage['monitor_id']=coverage.apply(lambda r:f"{r.site_id}-POC{int(r.poc):02d}",axis=1)
coverage=coverage[['site_id','monitor_id','state_fips','county_fips','site_num','poc','sample_duration','days_2023','calendar_days_2023','coverage_pct_2023','days_2024','calendar_days_2024','coverage_pct_2024','eligible','decision_reason']]
# eligible paired comparisons; means are from daily concentration values, at site+POC+duration level.
means=y.pivot(index=keys,columns='year',values='annual_mean')
records=y.pivot(index=keys,columns='year',values='records')
first=y.pivot(index=keys,columns='year',values='first_date'); last=y.pivot(index=keys,columns='year',values='last_date')
meta=df.groupby(keys,as_index=False).agg(latitude=('latitude','first'),longitude=('longitude','first'),units=('units','first'))
comp_rows=[]
for _,r in coverage[coverage.eligible].iterrows():
    k=(int(r.state_fips),int(r.county_fips),int(r.site_num),int(r.poc),r.sample_duration)
    m23=float(means.loc[k,2023]); m24=float(means.loc[k,2024])
    comp_rows.append({
       'site_id':r.site_id,'monitor_id':r.monitor_id,'state_fips':int(r.state_fips),'county_fips':int(r.county_fips),'site_num':int(r.site_num),'poc':int(r.poc),'sample_duration':r.sample_duration,
       'latitude':float(meta.set_index(keys).loc[k,'latitude']),'longitude':float(meta.set_index(keys).loc[k,'longitude']),
       'units':meta.set_index(keys).loc[k,'units'], 'valid_days_2023':int(r.days_2023),'annual_mean_2023':m23,
       'valid_days_2024':int(r.days_2024),'annual_mean_2024':m24,'change_2024_minus_2023':m24-m23,
       'percent_change':(100*(m24-m23)/m23 if m23!=0 else None),
       'coverage_pct_2023':float(r.coverage_pct_2023),'coverage_pct_2024':float(r.coverage_pct_2024)
    })
compdf=pd.DataFrame(comp_rows)
# Stable ordering & sensible numeric output.
if not compdf.empty:
    for c in ['annual_mean_2023','annual_mean_2024','change_2024_minus_2023','percent_change','latitude','longitude']:
        compdf[c]=compdf[c].round(4 if c in ['annual_mean_2023','annual_mean_2024','change_2024_minus_2023','percent_change'] else 6)
    compdf=compdf.sort_values(['county_fips','site_num','poc','sample_duration'])
coverage=coverage.sort_values(['county_fips','site_num','poc','sample_duration'])
compdf.to_csv(out/'pa_monitor_comparison.csv',index=False)
coverage.to_csv(out/'site_coverage.csv',index=False)
print('coverage rows',len(coverage),'eligible',int(coverage.eligible.sum()),'sites eligible',coverage[coverage.eligible].site_id.nunique())
print('by duration\n',coverage.groupby(['sample_duration','eligible']).size().to_string())
print(compdf.head().to_string(index=False))