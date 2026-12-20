import os,pathlib,pandas as pd,numpy as np,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=pd.read_csv(W/'pa_monitor_comparison.csv'); v=pd.read_csv(W/'site_coverage.csv')
raw=pd.read_csv(D/'pm25_daily.csv'); raw=raw[raw.state_fips.eq(42)]
assert len(c)==82 and c.supported_by_screen.all() and len(v)==220 and v.site_id.nunique()==50
assert set(c.site_id)==set(v.loc[v.screen_supported,'site_id'])
assert set(c[['site_id','poc','sample_duration']].itertuples(index=False,name=None)) == set(v.loc[v.screen_supported,['site_id','poc','sample_duration']].itertuples(index=False,name=None))
# independent yearly summaries check maximum error
errs=[]
for _,r in c.iterrows():
 for y in (2023,2024):
  x=raw[(raw.county_fips==r.county_fips)&(raw.site_num==r.site_num)&(raw.poc==r.poc)&(raw.sample_duration==r.sample_duration)&(raw.date_local.str.startswith(str(y)))]
  errs.append(abs(x.pm25_daily_mean.mean()-r[f'mean_{y}']))
assert max(errs)<1e-5, max(errs)
print('comparison columns',c.columns.tolist())
print('coverage columns',v.columns.tolist())
print('supported sites county',c[['site_id','county_name']].drop_duplicates().sort_values('site_id').to_dict('records'))
print('unsupported sites county',v.loc[~v.site_id.isin(c.site_id),['site_id','county_name']].drop_duplicates().sort_values('site_id').to_dict('records'))
print('independent max mean error',max(errs))
print('row totals',len(raw),len(c),len(v),'candidate mean changes min/max',c.mean_change_2024_minus_2023.min(),c.mean_change_2024_minus_2023.max())
