import os,pathlib,pandas as pd,numpy as np,json
DROOT=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(DROOT/'pm25_daily.csv'); pa=df[df.state_fips.eq(42)].copy(); pa['date']=pd.to_datetime(pa.date_local); pa['year']=pa.date.dt.year
county_geo=json.loads((DROOT/'counties.geojson').read_text())
features=[f for f in county_geo['features'] if f['properties']['STATEFP']=='42']
county_names={int(f['properties']['COUNTYFP']):f['properties']['NAME'] for f in features}
# location metadata, CRS84 (lon/lat)
from shapely.geometry import shape,Point
from shapely.ops import unary_union
pa_union=unary_union([shape(f['geometry']) for f in features]); county_shapes={int(f['properties']['COUNTYFP']):shape(f['geometry']) for f in features}
meta=[]
for (st,co,si),g in pa.groupby(['state_fips','county_fips','site_num']):
 lat=float(g.latitude.iloc[0]); lon=float(g.longitude.iloc[0]); pairs=g[['latitude','longitude']].drop_duplicates().shape[0]
 meta.append({'state_fips':int(st),'county_fips':int(co),'site_num':int(si),'site_id':f'{int(st):02d}-{int(co):03d}-{int(si):04d}','county_name':county_names[int(co)],'latitude':lat,'longitude':lon,'coordinate_pairs':pairs,'within_pa_polygon':bool(pa_union.covers(Point(lon,lat))),'within_reported_county_polygon':bool(county_shapes[int(co)].covers(Point(lon,lat)))})
meta=pd.DataFrame(meta)
keys=['state_fips','county_fips','site_num','poc','sample_duration']
agg=[]
for k,g in pa.groupby(keys+['year'],sort=False):
 dates=g.date.drop_duplicates().sort_values(); gaps=dates.diff().dt.days.dropna(); cadence=int(gaps.mode().min()) if len(gaps) else np.nan; y=int(k[-1]); expected=int(np.ceil((365+(y==2024))/cadence)) if cadence else np.nan
 agg.append(dict(zip(keys+['year'],k),records=len(g),valid_dates=len(dates),months=int(dates.dt.month.nunique()),first=dates.min().date().isoformat(),last=dates.max().date().isoformat(),modal_gap_days=cadence,cadence_expected_records=expected,cadence_coverage_pct=100*len(dates)/expected if expected else np.nan,calendar_day_coverage_pct=100*len(dates)/(366 if y==2024 else 365),obs_count_median=float(g.observation_count.median()),mean=float(g.pm25_daily_mean.mean()),median=float(g.pm25_daily_mean.median()),q25=float(g.pm25_daily_mean.quantile(.25)),q75=float(g.pm25_daily_mean.quantile(.75))))
y=pd.DataFrame(agg)
# Long-form monitor/duration coverage rows, all keys including one-year-only
out=[]
for idx,g in y.groupby(keys,sort=True):
  st,co,si,poc,dur=idx; m=meta[(meta.state_fips==st)&(meta.county_fips==co)&(meta.site_num==si)].iloc[0]
  yrs={int(r.year):r for _,r in g.iterrows()}
  a=yrs.get(2023); b=yrs.get(2024)
  both=a is not None and b is not None
  same=bool(both and a.modal_gap_days==b.modal_gap_days)
  monthok=bool(both and a.months==12 and b.months==12)
  rateok=bool(both and min(a.cadence_coverage_pct,b.cadence_coverage_pct)>=80)
  passed=bool(both and same and monthok and rateok and m.coordinate_pairs==1 and m.within_pa_polygon and m.within_reported_county_polygon)
  if passed: reason='SUPPORTED: same site/POC/duration, modal cadence, full 12 months, and >=80% of cadence-expected dates in both years'
  elif not both: reason='Not present in both years for the same POC and sample duration'
  else:
    why=[]
    if not same: why.append('modal sampling cadence differs')
    if not monthok: why.append('not all 12 months represented in both years')
    if not rateok: why.append('below 80% of modal-cadence expected dates in at least one year')
    if m.coordinate_pairs!=1: why.append('site coordinates vary')
    if not m.within_pa_polygon or not m.within_reported_county_polygon: why.append('coordinate does not fall in reported PA county')
    reason='NOT SUPPORTED: '+'; '.join(why)
  r={'state_fips':st,'county_fips':co,'site_num':si,'site_id':m.site_id,'county_name':m.county_name,'poc':int(poc),'sample_duration':dur,'units':pa.units.iloc[0], 'latitude':m.latitude,'longitude':m.longitude,'coordinate_pairs':int(m.coordinate_pairs),'within_pa_polygon':m.within_pa_polygon,'within_reported_county_polygon':m.within_reported_county_polygon,'present_both_years_same_POC_duration':both,'same_modal_cadence':same if both else False,'screen_supported':passed,'screen_reason':reason}
  for yy,rr in [(2023,a),(2024,b)]:
    for field,source in [('records','records'),('valid_dates','valid_dates'),('months','months'),('first_date','first'),('last_date','last'),('modal_gap_days','modal_gap_days'),('cadence_expected_records','cadence_expected_records'),('cadence_coverage_pct','cadence_coverage_pct'),('calendar_day_coverage_pct','calendar_day_coverage_pct'),('observation_count_median','obs_count_median')]:
      r[f'{field}_{yy}']=getattr(rr,source) if rr is not None else (0 if field in ['records','valid_dates','months'] else np.nan)
  out.append(r)
coverage=pd.DataFrame(out).sort_values(['county_fips','site_num','sample_duration','poc'])
assert coverage.screen_supported.sum()==82
assert coverage.site_id.nunique()==50
coverage.to_csv(W/'site_coverage.csv',index=False,float_format='%.6f')
# Basic status summary
print('coverage rows/site',len(coverage),coverage.site_id.nunique(),'supported',coverage.screen_supported.sum(),'common',coverage.present_both_years_same_POC_duration.sum())
print('status',coverage.groupby(['sample_duration','screen_supported']).size().to_dict())
print('unsupported sites',sorted(set(coverage.site_id)-set(coverage.loc[coverage.screen_supported,'site_id'])))
print('supported sites',sorted(set(coverage.loc[coverage.screen_supported,'site_id'])))
print('missing month/cadence reason groups',coverage[coverage.present_both_years_same_POC_duration & ~coverage.screen_supported].screen_reason.value_counts().to_dict())
