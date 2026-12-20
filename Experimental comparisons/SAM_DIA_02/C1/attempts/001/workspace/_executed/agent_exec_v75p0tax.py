import os, json, math
import numpy as np, pandas as pd
from pathlib import Path
DATA=Path(os.environ['AGENT_DATA_DIR']); WS=Path(os.environ['AGENT_WORKSPACE'])
# Read source as strings to preserve zero-padded geographic/station codes.
raw=pd.read_csv(DATA/'pm25_daily.csv', dtype=str)
raw['state_fips']=raw.state_fips.str.zfill(2)
raw['county_fips']=raw.county_fips.str.zfill(3)
raw['site_num']=raw.site_num.str.zfill(4)
raw['poc']=raw.poc.str.zfill(2)
pa=raw.loc[raw.state_fips.eq('42')].copy()
pa['date']=pd.to_datetime(pa.date_local, errors='coerce')
pa['year']=pa.date.dt.year
pa['value']=pd.to_numeric(pa.pm25_daily_mean, errors='coerce')
# Source metadata / county enrichment
geo=json.load(open(DATA/'counties.geojson'))
county_lookup={f['properties']['GEOID']: f['properties']['NAME'] for f in geo['features']}
# Strict candidate observations: only full-day record types, compatible LC units, both requested calendar years.
accepted_durations={'24 HOUR','24-HR BLK AVG'}
obs=pa.loc[pa.year.isin([2023,2024]) & pa.sample_duration.isin(accepted_durations)].copy()
# Valid numeric observations; no arbitrary concentration cap or flag filtering.
obs=obs.loc[obs.value.notna() & np.isfinite(obs.value)].copy()
# Identify stable POCs that individually meet >=75% of calendar days in each year.
poc_counts=obs.groupby(['county_fips','site_num','poc','year']).date.nunique().unstack(fill_value=0)
for y in (2023,2024):
    if y not in poc_counts.columns: poc_counts[y]=0
poc_counts=poc_counts.reset_index()
thresholds={2023:math.ceil(.75*365), 2024:math.ceil(.75*366)}
qual=poc_counts.loc[(poc_counts[2023]>=thresholds[2023]) & (poc_counts[2024]>=thresholds[2024]),
                    ['county_fips','site_num','poc']].copy()
# Keep all eligible POCs for the coverage audit, but select one stable POC per site for estimates.
# Choose the POC with the strongest minimum annual coverage; tie-break by higher two-year total, then POC code.
eligible_detail=poc_counts.merge(qual,on=['county_fips','site_num','poc'],validate='one_to_one')
eligible_detail['minimum_coverage']=np.minimum(eligible_detail[2023]/365,eligible_detail[2024]/366)
eligible_detail=eligible_detail.sort_values(['county_fips','site_num','minimum_coverage',2023,2024,'poc'],ascending=[True,True,False,False,False,True])
selected=eligible_detail.drop_duplicates(['county_fips','site_num'])[['county_fips','site_num','poc']].copy()
# Check that each selected monitor's accepted duration code does not change across years.
qobs=obs.merge(selected, on=['county_fips','site_num','poc'], how='inner', validate='many_to_one')
qual_durs=qobs.groupby(['county_fips','site_num','poc']).sample_duration.nunique()
assert (qual_durs==1).all(), 'A qualifying POC changed 24-hour duration code'
# Location at site level; source reports one coordinate pair per site.
site_coords=pa.groupby(['county_fips','site_num']).agg(latitude=('latitude','first'),longitude=('longitude','first')).reset_index()
site_coord_var=pa.groupby(['county_fips','site_num'])[['latitude','longitude']].nunique().max().max()
assert site_coord_var==1
site_coords['latitude']=pd.to_numeric(site_coords.latitude)
site_coords['longitude']=pd.to_numeric(site_coords.longitude)
# Site-day values: average qualifying POC values within a site/date, then give each observed day equal weight.
qobs['month_day']=qobs.date.dt.strftime('%m-%d')
site_day=qobs.groupby(['county_fips','site_num','year','date','month_day'],as_index=False).value.mean().rename(columns={'value':'site_day_mean_ug_m3'})
# Core site-year coverage for selected stable POCs.
site_year=site_day.groupby(['county_fips','site_num','year']).agg(
    n_days=('date','nunique'), annual_mean=('site_day_mean_ug_m3','mean')).reset_index()
# Full-year annual means, rounded only for output.
annual=site_year.pivot(index=['county_fips','site_num'],columns='year',values=['n_days','annual_mean'])
annual.columns=[f'{a}_{b}' for a,b in annual.columns]
annual=annual.reset_index()
# Matched calendar month/day summaries exclude Feb 29 by construction; this aligns season, not weather episodes.
wide=site_day.pivot(index=['county_fips','site_num','month_day'],columns='year',values='site_day_mean_ug_m3').reset_index()
wide=wide.rename(columns={2023:'2023',2024:'2024'})
paired=wide.dropna(subset=['2023','2024']).copy()
paired['delta']=paired['2024']-paired['2023']
pairstats=paired.groupby(['county_fips','site_num']).agg(
    paired_mmdd_days=('month_day','nunique'),
    paired_mean_2023=('2023','mean'), paired_mean_2024=('2024','mean'),
    paired_mean_delta=('delta','mean')).reset_index()
pairstats['paired_mmdd_coverage_pct']=100*pairstats.paired_mmdd_days/365
# Eligible sites: >=1 stable POC and >=75% of common month/day pairs.
assert (pairstats.paired_mmdd_days>=math.ceil(.75*365)).all()
# build comparison
comp=annual.merge(pairstats,on=['county_fips','site_num'],validate='one_to_one')
comp=comp.merge(selected.rename(columns={'poc':'comparison_poc'}),on=['county_fips','site_num'],validate='one_to_one')
comp=comp.merge(qobs.groupby(['county_fips','site_num']).sample_duration.unique().rename('sample_duration_codes').reset_index(),on=['county_fips','site_num'])
comp['sample_duration_codes']=comp.sample_duration_codes.map(lambda x:', '.join(sorted(x)))
comp=comp.merge(site_coords,on=['county_fips','site_num'],validate='one_to_one')
comp['state_fips']='42'
comp['site_id']='42-'+comp.county_fips+'-'+comp.site_num
comp['county_name']=comp.county_fips.map(lambda c:county_lookup.get('42'+c,''))
comp['annual_mean_difference_2024_minus_2023_ug_m3']=comp['annual_mean_2024']-comp['annual_mean_2023']
comp['annual_mean_change_pct_vs_2023']=np.where(comp['annual_mean_2023']!=0,100*comp.annual_mean_difference_2024_minus_2023_ug_m3/comp.annual_mean_2023,np.nan)
comp['coverage_pct_2023']=100*comp['n_days_2023']/365
comp['coverage_pct_2024']=100*comp['n_days_2024']/366
comp['units']='Micrograms/cubic meter (LC)'
# Name columns specifically for report.
comp=comp.rename(columns={'n_days_2023':'valid_site_days_2023','n_days_2024':'valid_site_days_2024',
                          'annual_mean_2023':'annual_mean_2023_ug_m3','annual_mean_2024':'annual_mean_2024_ug_m3',
                          'paired_mean_2023':'paired_mmdd_mean_2023_ug_m3','paired_mean_2024':'paired_mmdd_mean_2024_ug_m3',
                          'paired_mean_delta':'paired_mmdd_mean_difference_2024_minus_2023_ug_m3'})
comp_cols=['state_fips','county_fips','site_num','site_id','county_name','latitude','longitude','units','sample_duration_codes','comparison_poc',
           'valid_site_days_2023','coverage_pct_2023','annual_mean_2023_ug_m3','valid_site_days_2024','coverage_pct_2024','annual_mean_2024_ug_m3',
           'annual_mean_difference_2024_minus_2023_ug_m3','annual_mean_change_pct_vs_2023','paired_mmdd_days','paired_mmdd_coverage_pct',
           'paired_mmdd_mean_2023_ug_m3','paired_mmdd_mean_2024_ug_m3','paired_mmdd_mean_difference_2024_minus_2023_ug_m3']
comp=comp[comp_cols].sort_values(['county_fips','site_num']).reset_index(drop=True)
# Site coverage for all PA sites with any accepted 24h observations.
all_site_days=obs.groupby(['county_fips','site_num','year']).date.nunique().unstack(fill_value=0)
for y in (2023,2024):
    if y not in all_site_days.columns: all_site_days[y]=0
all_site_days=all_site_days.rename(columns={2023:'all_24h_days_any_poc_2023',2024:'all_24h_days_any_poc_2024'}).reset_index()
all_site_pocs=obs.groupby(['county_fips','site_num']).poc.nunique().rename('n_pocs_with_24h_records').reset_index()
# POC maximum coverage, with best POC per year (not necessarily same POC).
max_poc=poc_counts.copy()
for y in (2023,2024):
    max_poc[y]=pd.to_numeric(max_poc[y])
maxes=max_poc.groupby(['county_fips','site_num']).agg(max_single_poc_days_2023=(2023,'max'),max_single_poc_days_2024=(2024,'max')).reset_index()
qual_sites=qual.groupby(['county_fips','site_num']).poc.agg(lambda x:', '.join(sorted(x))).rename('qualifying_pocs').reset_index()
qual_counts=qual.groupby(['county_fips','site_num']).poc.nunique().rename('n_qualifying_pocs').reset_index()
selected_audit=selected.rename(columns={'poc':'comparison_poc'})
# comparison basis coverage counts for selected POCs only
basis=site_day.groupby(['county_fips','site_num','year']).date.nunique().unstack(fill_value=0)
for y in (2023,2024):
    if y not in basis.columns: basis[y]=0
basis=basis.rename(columns={2023:'comparison_basis_days_2023',2024:'comparison_basis_days_2024'}).reset_index()
pair_cov=pairstats[['county_fips','site_num','paired_mmdd_days','paired_mmdd_coverage_pct']]
cover=site_coords.merge(all_site_days,on=['county_fips','site_num'],how='left').merge(all_site_pocs,on=['county_fips','site_num'],how='left').merge(maxes,on=['county_fips','site_num'],how='left').merge(qual_sites,on=['county_fips','site_num'],how='left').merge(qual_counts,on=['county_fips','site_num'],how='left').merge(selected_audit,on=['county_fips','site_num'],how='left').merge(basis,on=['county_fips','site_num'],how='left').merge(pair_cov,on=['county_fips','site_num'],how='left')
for c in ['comparison_basis_days_2023','comparison_basis_days_2024','paired_mmdd_days']:
    cover[c]=cover[c].fillna(0).astype(int)
cover['coverage_pct_2023_basis']=100*cover.comparison_basis_days_2023/365
cover['coverage_pct_2024_basis']=100*cover.comparison_basis_days_2024/366
cover['paired_mmdd_coverage_pct']=cover.paired_mmdd_coverage_pct.fillna(0)
cover['state_fips']='42'; cover['site_id']='42-'+cover.county_fips+'-'+cover.site_num
cover['county_name']=cover.county_fips.map(lambda c:county_lookup.get('42'+c,''))
cover['comparable']=cover.qualifying_pocs.notna() & (cover.paired_mmdd_days>=math.ceil(.75*365))
def reason(r):
    if r['comparable']:
        return 'Comparable: >=75% coverage for a stable 24-hour POC in each year and >=75% matched month-day coverage.'
    if not pd.notna(r['qualifying_pocs']):
        return 'Not comparable: no single 24-hour POC met >=75% calendar-day coverage in both years.'
    return 'Not comparable: matched month-day coverage below 75%.'
cover['decision_reason']=cover.apply(reason,axis=1)
cover=cover.rename(columns={'latitude':'latitude','longitude':'longitude'})
cover_cols=['state_fips','county_fips','site_num','site_id','county_name','latitude','longitude','n_pocs_with_24h_records',
            'all_24h_days_any_poc_2023','all_24h_days_any_poc_2024','max_single_poc_days_2023','max_single_poc_days_2024',
            'n_qualifying_pocs','qualifying_pocs','comparison_poc','comparison_basis_days_2023','coverage_pct_2023_basis','comparison_basis_days_2024','coverage_pct_2024_basis',
            'paired_mmdd_days','paired_mmdd_coverage_pct','comparable','decision_reason']
cover=cover[cover_cols].sort_values(['county_fips','site_num']).reset_index(drop=True)
# Ensure integer columns remain integer-ish and output rounded numeric fields.
for c in ['latitude','longitude']:
    comp[c]=comp[c].round(6); cover[c]=cover[c].round(6)
for c in comp.columns:
    if c.endswith('_pct') or c.startswith('coverage_pct'):
        comp[c]=comp[c].round(2)
for c in ['annual_mean_2023_ug_m3','annual_mean_2024_ug_m3','annual_mean_difference_2024_minus_2023_ug_m3','annual_mean_change_pct_vs_2023',
          'paired_mmdd_mean_2023_ug_m3','paired_mmdd_mean_2024_ug_m3','paired_mmdd_mean_difference_2024_minus_2023_ug_m3']:
    comp[c]=comp[c].round(6)
for c in cover.columns:
    if 'pct' in c: cover[c]=cover[c].round(2)
comp.to_csv(WS/'pa_monitor_comparison.csv',index=False)
cover.to_csv(WS/'site_coverage.csv',index=False)
print('rows comparison',len(comp),'coverage',len(cover),'qual POCs',len(qual),'sites eligible',cover.comparable.sum())
print('excluded summary',cover.loc[~cover.comparable,['site_id','all_24h_days_any_poc_2023','all_24h_days_any_poc_2024','max_single_poc_days_2023','max_single_poc_days_2024']].to_string(index=False))
print(comp[['site_id','annual_mean_2023_ug_m3','annual_mean_2024_ug_m3','annual_mean_difference_2024_minus_2023_ug_m3','paired_mmdd_days']].head().to_string(index=False))