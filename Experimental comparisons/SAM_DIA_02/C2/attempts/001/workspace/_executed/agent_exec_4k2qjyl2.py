import os,pathlib,pandas as pd
v=pd.read_csv(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'site_coverage.csv')
c=v[v.present_both_years_same_POC_duration]
print('common',len(c),'same cadence all',c.same_modal_cadence.value_counts(dropna=False).to_dict())
print('unsupported reasons',c.loc[~c.screen_supported,'screen_reason'].value_counts().to_dict())
# Verify exact output metrics raw formulas/ranges and status/count reconcile
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; r=pd.read_csv(p); r=r[r.state_fips.eq(42)].copy(); r['year']=pd.to_datetime(r.date_local).dt.year
x=pd.read_csv(pathlib.Path(os.environ['AGENT_WORKSPACE'])/'pa_monitor_comparison.csv')
print('units',r.units.unique(),'durations',r.sample_duration.value_counts().to_dict(),'nulls selected',r[['pm25_daily_mean','observation_count','latitude','longitude']].isna().sum().to_dict())
print('dates',r.date_local.min(),r.date_local.max(),'coord siten',r.groupby(['county_fips','site_num'])[['latitude','longitude']].nunique().max().to_dict())
