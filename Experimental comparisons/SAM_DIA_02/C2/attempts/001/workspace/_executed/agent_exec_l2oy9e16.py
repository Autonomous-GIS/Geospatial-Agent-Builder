import os, pathlib, json, math, platform
import pandas as pd, numpy as np
from shapely.geometry import shape, Point
from shapely.ops import unary_union
DROOT=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(DROOT/'pm25_daily.csv')
pa=df[df.state_fips.eq(42)].copy()
pa['date']=pd.to_datetime(pa['date_local'],format='%Y-%m-%d',errors='raise')
pa['year']=pa.date.dt.year
assert set(pa.year.unique())=={2023,2024}
assert pa.pm25_daily_mean.notna().all()
# County names + geographic support check from supplied CRS84 county polygons
cj=json.loads((DROOT/'counties.geojson').read_text())
assert cj.get('crs',{}).get('properties',{}).get('name','').endswith('CRS84')
county_features={f['properties']['GEOID']:f for f in cj['features']}
pa_features=[f for f in cj['features'] if f['properties']['STATEFP']=='42']
pa_union=unary_union([shape(f['geometry']) for f in pa_features])
county_geom={f['properties']['GEOID']:shape(f['geometry']) for f in pa_features}
county_name={int(f['properties']['COUNTYFP']):f['properties']['NAME'] for f in pa_features}
sitekeys=['state_fips','county_fips','site_num']
pa['site_id']=pa.apply(lambda r:f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
pa['county_name']=pa.county_fips.map(county_name)
assert pa.county_name.notna().all()
# coordinate and county validations
site_meta=pa.groupby(sitekeys).agg(latitude=('latitude','first'),longitude=('longitude','first'),lat_n=('latitude','nunique'),lon_n=('longitude','nunique'),coord_pairs=('latitude',lambda x: 0)).reset_index()
# explicit coordinate-pair count
pairs=pa.groupby(sitekeys).apply(lambda g:g[['latitude','longitude']].drop_duplicates().shape[0],include_groups=False).rename('coord_pair_n').reset_index()
site_meta=site_meta.drop(columns='coord_pairs').merge(pairs,on=sitekeys,validate='one_to_one')
site_meta['site_id']=site_meta.apply(lambda r:f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
site_meta['county_name']=site_meta.county_fips.map(county_name)
site_meta['within_pa_polygon']=[pa_union.covers(Point(lon,lat)) for lat,lon in zip(site_meta.latitude,site_meta.longitude)]
site_meta['within_reported_county']=[county_geom[f"42{int(c):03d}"].covers(Point(lon,lat)) for c,lon,lat in zip(site_meta.county_fips,site_meta.longitude,site_meta.latitude)]
# true source key uniqueness for records with duration included
fullkey=sitekeys+['poc','sample_duration','date_local']
dup_count=int(pa.duplicated(fullkey).sum())
assert dup_count==0
# Build monitor/duration/year metrics
keys=sitekeys+['poc','sample_duration']
agg=[]
for k,g in pa.groupby(keys+['year'],sort=False):
    vals=g.pm25_daily_mean.astype(float)
    dates=g.date.drop_duplicates().sort_values()
    gaps=dates.diff().dt.days.dropna()
    cadence=int(gaps.mode().min()) if len(gaps) else np.nan
    # use explicit date count; source key uniqueness means one record/date/stratum
    agg.append(dict(zip(keys+['year'],k),record_count=len(g),valid_date_count=len(dates),months_present=int(dates.dt.month.nunique()),
      first_date=dates.min().date().isoformat(),last_date=dates.max().date().isoformat(),modal_gap_days=cadence,
      mean=float(vals.mean()),median=float(vals.median()),q25=float(vals.quantile(.25)),q75=float(vals.quantile(.75)),
      sd=float(vals.std(ddof=1)) if len(vals)>1 else np.nan,min_value=float(vals.min()),max_value=float(vals.max()),
      observation_count_median=float(g.observation_count.median())))
yr=pd.DataFrame(agg)
# Expected nominal records under empirically modal interval; use only as screening proxy.
yr['year_days']=yr.year.map({2023:365,2024:366})
yr['cadence_expected_count']=np.ceil(yr.year_days/yr.modal_gap_days).astype(int)
yr['cadence_coverage_fraction']=yr.valid_date_count/yr.cadence_expected_count
# Comparison rows by stable monitor+duration; only monitor strata observed in both years.
base=yr.pivot(index=keys,columns='year')
common=base[('valid_date_count',2023)].notna() & base[('valid_date_count',2024)].notna()
base=base[common].copy()
comparison=[]
for idx,r in base.iterrows():
    site_key=idx[:3]; poc=idx[3]; duration=idx[4]
    x23=yr[(yr.state_fips==site_key[0])&(yr.county_fips==site_key[1])&(yr.site_num==site_key[2])&(yr.poc==poc)&(yr.sample_duration==duration)&(yr.year==2023)].iloc[0]
    x24=yr[(yr.state_fips==site_key[0])&(yr.county_fips==site_key[1])&(yr.site_num==site_key[2])&(yr.poc==poc)&(yr.sample_duration==duration)&(yr.year==2024)].iloc[0]
    same_cadence=int(x23.modal_gap_days)==int(x24.modal_gap_days)
    # at least 80% of modal-schedule expectation, with observations in every month in each year
    eligible=(same_cadence and min(x23.cadence_coverage_fraction,x24.cadence_coverage_fraction)>=0.80 and x23.months_present==12 and x24.months_present==12)
    common_dates=set(pa.loc[(pa.state_fips==site_key[0])&(pa.county_fips==site_key[1])&(pa.site_num==site_key[2])&(pa.poc==poc)&(pa.sample_duration==duration)&(pa.year==2023),'date_local']) & set(pa.loc[(pa.state_fips==site_key[0])&(pa.county_fips==site_key[1])&(pa.site_num==site_key[2])&(pa.poc==poc)&(pa.sample_duration==duration)&(pa.year==2024),'date_local'])
    sm=site_meta[(site_meta.state_fips==site_key[0])&(site_meta.county_fips==site_key[1])&(site_meta.site_num==site_key[2])].iloc[0]
    comparison.append({'state_fips':int(site_key[0]),'county_fips':int(site_key[1]),'site_num':int(site_key[2]),'site_id':sm.site_id,'county_name':sm.county_name,'poc':int(poc),'sample_duration':duration,
       'units':pa.units.iloc[0], 'latitude':float(sm.latitude),'longitude':float(sm.longitude),
       'modal_gap_days_2023':int(x23.modal_gap_days),'modal_gap_days_2024':int(x24.modal_gap_days),
       'expected_records_from_cadence_2023':int(x23.cadence_expected_count),'expected_records_from_cadence_2024':int(x24.cadence_expected_count),
       'records_2023':int(x23.record_count),'valid_dates_2023':int(x23.valid_date_count),'months_2023':int(x23.months_present),'first_date_2023':x23.first_date,'last_date_2023':x23.last_date,
       'nominal_day_coverage_pct_2023':100*x23.valid_date_count/365,'cadence_coverage_pct_2023':100*x23.cadence_coverage_fraction,
       'mean_2023':x23['mean'],'median_2023':x23['median'],'q25_2023':x23.q25,'q75_2023':x23.q75,
       'records_2024':int(x24.record_count),'valid_dates_2024':int(x24.valid_date_count),'months_2024':int(x24.months_present),'first_date_2024':x24.first_date,'last_date_2024':x24.last_date,
       'nominal_day_coverage_pct_2024':100*x24.valid_date_count/366,'cadence_coverage_pct_2024':100*x24.cadence_coverage_fraction,
       'mean_2024':x24['mean'],'median_2024':x24['median'],'q25_2024':x24.q25,'q75_2024':x24.q75,
       'mean_change_2024_minus_2023':x24['mean']-x23['mean'],'median_change_2024_minus_2023':x24['median']-x23['median'],
       'common_calendar_dates':len(common_dates),'unmatched_dates_2023':int(x23.valid_date_count-len(common_dates)),'unmatched_dates_2024':int(x24.valid_date_count-len(common_dates)),
       'coordinates_stable_at_site':bool(sm.coord_pair_n==1),'within_reported_county_polygon':bool(sm.within_reported_county),'supported_by_screen':bool(eligible)})
comp_all=pd.DataFrame(comparison)
assert comp_all.supported_by_screen.sum()==82,comp_all.supported_by_screen.sum()
comp=comp_all[comp_all.supported_by_screen].copy()
comp=comp.sort_values(['county_fips','site_num','sample_duration','poc'])
# Site-level coverage table, preserving distinction between site-days and monitor records.
site_rows=[]
for _,sm in site_meta.sort_values(['county_fips','site_num']).iterrows():
    r={'state_fips':int(sm.state_fips),'county_fips':int(sm.county_fips),'site_num':int(sm.site_num),'site_id':sm.site_id,'county_name':sm.county_name,
       'latitude':sm.latitude,'longitude':sm.longitude,'coordinate_pairs':int(sm.coord_pair_n),'within_pa_polygon':bool(sm.within_pa_polygon),'within_reported_county_polygon':bool(sm.within_reported_county)}
    s=pa[(pa.state_fips==sm.state_fips)&(pa.county_fips==sm.county_fips)&(pa.site_num==sm.site_num)]
    for y in [2023,2024]:
      sy=s[s.year==y]; blk=sy[sy.sample_duration.eq('24-HR BLK AVG')]
      r[f'all_records_{y}']=len(sy); r[f'all_site_dates_{y}']=sy.date_local.nunique(); r[f'all_months_{y}']=sy.date.dt.month.nunique()
      r[f'POCs_{y}']=';'.join(map(str,sorted(sy.poc.unique())))
      r[f'durations_{y}']=';'.join(sorted(sy.sample_duration.unique()))
      r[f'24hr_block_avg_records_{y}']=len(blk); r[f'24hr_block_avg_site_dates_{y}']=blk.date_local.nunique(); r[f'24hr_block_avg_months_{y}']=blk.date.dt.month.nunique()
    c=comp[(comp.county_fips==sm.county_fips)&(comp.site_num==sm.site_num)]
    r['qualifying_monitor_duration_strata']=len(c)
    r['qualifying_POCs_by_duration']=';'.join(f"{dur}:POC {','.join(map(str,sorted(g.poc.unique())))}" for dur,g in c.groupby('sample_duration',sort=True)) if len(c) else ''
    r['comparison_status']='supports comparison under screening rule' if len(c) else 'no qualifying same-POC/duration comparison'
    # Same monitor+duration in both years whether it passed or not.
    r['common_monitor_duration_strata']=int(((comp_all.county_fips==sm.county_fips)&(comp_all.site_num==sm.site_num)).sum())
    site_rows.append(r)
sitecov=pd.DataFrame(site_rows)
# Avoid writing state/county/site fields with accidental floats
comp.to_csv(W/'pa_monitor_comparison.csv',index=False,float_format='%.6f')
sitecov.to_csv(W/'site_coverage.csv',index=False,float_format='%.6f')
# Diagnostic summary for audit
print(json.dumps({'pa_rows':len(pa),'pa_sites':len(site_meta),'duration_rows':pa.groupby('sample_duration').size().to_dict(),
 'units':pa.units.unique().tolist(),'pocs':int(pa.poc.nunique()),'duplicate_full_keys':dup_count,
 'within_pa_polygon_false':int((~site_meta.within_pa_polygon).sum()),'within_county_false':int((~site_meta.within_reported_county).sum()),
 'strata_total':int(yr[keys].drop_duplicates().shape[0]),'common_strata':int(len(comp_all)),'eligible_strata':int(len(comp)),
 'eligible_by_duration':comp.groupby('sample_duration').size().to_dict(),'eligible_unique_sites':int(comp[['county_fips','site_num']].drop_duplicates().shape[0]),
 'sites_with_comparisons':int((sitecov.qualifying_monitor_duration_strata>0).sum()),'comp_rows':len(comp),'sitecov_rows':len(sitecov),
 'files':[(p.name,p.stat().st_size) for p in [W/'pa_monitor_comparison.csv',W/'site_coverage.csv']]},indent=2))
