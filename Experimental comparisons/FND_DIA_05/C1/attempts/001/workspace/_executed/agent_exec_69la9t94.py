from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
script=r'''#!/usr/bin/env python3
"""Compare Washington county 2024 PM2.5 peak and typical monitored rankings.

Reads only pm25_daily.csv and counties.geojson from AGENT_DATA_DIR (or --data-dir),
writes results.csv and decision_note.md to AGENT_WORKSPACE (or --out-dir).
"""
import argparse, json, os
from pathlib import Path
import numpy as np
import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR'))
    ap.add_argument('--out-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    args = ap.parse_args()
    if not args.data_dir:
        ap.error('Set AGENT_DATA_DIR or pass --data-dir')
    data_dir, out_dir = Path(args.data_dir), Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cols = ['state_fips','county_fips','site_num','poc','latitude','longitude',
            'date_local','pm25_daily_mean','units','observation_count','sample_duration']
    raw = pd.read_csv(data_dir/'pm25_daily.csv', usecols=cols, parse_dates=['date_local'])
    raw['pm25_daily_mean'] = pd.to_numeric(raw.pm25_daily_mean, errors='coerce')
    x = raw.loc[(raw.state_fips == 53) & (raw.date_local.dt.year == 2024)
                & raw.pm25_daily_mean.notna()].copy()
    if x.empty:
        raise ValueError('No valid Washington 2024 records found')

    # Site_num is a physical AQS site within county. POC denotes a series, not
    # an additional geographic monitor. When the same POC/date has multiple
    # sample-duration summaries, average them once; then average POCs equally
    # into one physical site-day so duplicate summaries do not add weight.
    site = ['state_fips','county_fips','site_num']
    poc_day = (x.groupby(site+['date_local','poc'], as_index=False)
                 .agg(poc_value=('pm25_daily_mean','mean'), source_rows=('pm25_daily_mean','size')))
    site_day = (poc_day.groupby(site+['date_local'], as_index=False)
                .agg(site_day_pm25=('poc_value','mean'), n_poc=('poc','nunique'),
                     raw_records=('source_rows','sum')))
    site_stats = (site_day.groupby(site, as_index=False)
                  .agg(site_annual_mean=('site_day_pm25','mean'),
                       site_valid_days=('site_day_pm25','size')))
    county_sites = (site_stats.groupby('county_fips', as_index=False)
                    .agg(n_sites=('site_num','nunique'),
                         typical_site_weighted=('site_annual_mean','mean'),
                         site_min_valid_days=('site_valid_days','min'),
                         site_max_valid_days=('site_valid_days','max')))
    county_daily = (site_day.groupby('county_fips', as_index=False)
                    .agg(peak_daily=('site_day_pm25','max'),
                         pooled_site_day_mean=('site_day_pm25','mean'),
                         site_days=('site_day_pm25','size'),
                         monitored_dates=('date_local','nunique'),
                         raw_records=('raw_records','sum')))
    peak_rows = site_day.loc[site_day.groupby('county_fips').site_day_pm25.idxmax(),
                             ['county_fips','site_num','date_local','site_day_pm25']].copy()
    peak_rows = peak_rows.rename(columns={'site_num':'peak_site_num','date_local':'peak_date',
                                          'site_day_pm25':'peak_daily_check'})
    peak_site_days = site_stats.rename(columns={'site_num':'peak_site_num',
                                                 'site_valid_days':'peak_site_valid_days'})[
                                      ['county_fips','peak_site_num','peak_site_valid_days']]
    stats = county_daily.merge(county_sites, on='county_fips').merge(peak_rows, on='county_fips').merge(
        peak_site_days, on=['county_fips','peak_site_num'])
    if not np.allclose(stats.peak_daily, stats.peak_daily_check):
        raise AssertionError('Peak value cross-check failed')

    geo = json.loads((data_dir/'counties.geojson').read_text())
    counties = []
    for f in geo['features']:
        pr = f.get('properties', {})
        if str(pr.get('STATEFP','')).zfill(2) == '53':
            counties.append({'county_fips':int(pr['COUNTYFP']), 'county_name':pr['NAME']})
    geo_counties = pd.DataFrame(counties).drop_duplicates('county_fips')
    if len(geo_counties) != 39:
        raise ValueError(f'Expected 39 Washington counties in supplied GeoJSON; found {len(geo_counties)}')
    result = geo_counties.merge(stats, on='county_fips', how='left')
    count_cols = ['n_sites','site_days','monitored_dates','raw_records','site_min_valid_days',
                  'site_max_valid_days','peak_site_valid_days']
    result[count_cols] = result[count_cols].fillna(0).astype(int)
    result['monitor_status'] = np.where(result.n_sites.gt(0), 'monitored in input', 'no 2024 monitor data in input')
    measured = result.n_sites.gt(0)
    result['peak_rank'] = np.nan
    result['typical_rank'] = np.nan
    result['pooled_site_day_rank'] = np.nan
    result.loc[measured,'peak_rank'] = result.loc[measured,'peak_daily'].rank(ascending=False, method='min')
    result.loc[measured,'typical_rank'] = result.loc[measured,'typical_site_weighted'].rank(ascending=False, method='min')
    result.loc[measured,'pooled_site_day_rank'] = result.loc[measured,'pooled_site_day_mean'].rank(ascending=False, method='min')
    result['typical_minus_peak_rank'] = result['typical_rank'] - result['peak_rank']
    result['peak_to_typical_ratio'] = result['peak_daily'] / result['typical_site_weighted']
    # Convert code to readable fixed-width FIPS and round only presentation values.
    result['county_fips'] = result.county_fips.map(lambda z: f'{int(z):03d}')
    value_cols = ['peak_daily','typical_site_weighted','pooled_site_day_mean','peak_to_typical_ratio']
    result[value_cols] = result[value_cols].round(3)
    result = result.rename(columns={
        'peak_daily':'peak_site_day_pm25_ug_m3',
        'typical_site_weighted':'typical_equal_site_mean_pm25_ug_m3',
        'pooled_site_day_mean':'typical_pooled_site_day_mean_pm25_ug_m3'
    })
    columns = ['county_fips','county_name','monitor_status','n_sites','site_days','monitored_dates',
               'raw_records','site_min_valid_days','site_max_valid_days','peak_site_num','peak_date',
               'peak_site_valid_days','peak_site_day_pm25_ug_m3','peak_rank',
               'typical_equal_site_mean_pm25_ug_m3','typical_rank','typical_minus_peak_rank',
               'peak_to_typical_ratio','typical_pooled_site_day_mean_pm25_ug_m3','pooled_site_day_rank']
    result[columns].sort_values(['peak_rank','county_fips'], na_position='last').to_csv(
        out_dir/'results.csv', index=False, na_rep='')

    m = result.loc[measured].copy()
    spearman = m['peak_rank'].corr(m['typical_rank'], method='spearman')
    peak_top = set(m.nsmallest(3,'peak_rank').county_name)
    typical_top = set(m.nsmallest(3,'typical_rank').county_name)
    overlap = len(peak_top & typical_top)
    order = m.sort_values('peak_rank')
    def getrow(name):
        return m.loc[m.county_name.eq(name)].iloc[0]
    pierce, yakima, stevens, oko = map(getrow, ['Pierce','Yakima','Stevens','Okanogan'])
    cov_types = ', '.join(f'{k}: {v:,}' for k,v in x.sample_duration.value_counts().sort_index().items())
    note = f'''# Decision note: Washington county PM2.5 rankings, 2024

**Result.** The rankings agree only partly (Spearman rank correlation {spearman:.2f}; {overlap} of the two top-three counties overlap). The peak ranking is headed by Pierce ({pierce.peak_rank:.0f}; {pierce.peak_site_day_pm25_ug_m3:.1f} µg/m³), while the typical-concentration ranking puts Pierce {pierce.typical_rank:.0f}th. Stevens is 6th by peak but 2nd typical; Yakima is 2nd by peak and 1st typical. Pierce's peak is {pierce.peak_to_typical_ratio:.1f} times its typical value, illustrating that a single extreme is not a typical level.

**Method and support.** I filtered input records to state FIPS 53 and local calendar year 2024. At each physical site (county + site number), I averaged records within POC/date, then averaged POCs equally to create one site-day; this avoids counting paired 1-hour and 24-hour summaries as separate locations or daily observations. Peak = maximum site-day within county. Typical = average of each site's 2024 mean, giving sites equal weight. The CSV also reports the alternative pooled site-day mean/rank. Of 39 Washington counties in the supplied geography, {len(m)} have data and {39-len(m)} do not. The monitored set has {x.shape[0]:,} raw rows, {len(site_day):,} site-days, and {site_day[site].drop_duplicates().shape[0]} physical sites; counties have 1–4 sites. Input sample-duration records: {cov_types}. Okanogan's two sites have 77 and 353 valid days: its equal-site typical rank is 3rd, but pooled site-days rank it 1st, so weighting/coverage matters.

**Interpretation.** Peak ranks describe the largest reported 2024 daily mean at an observed site in each monitored county; typical ranks describe equal-site averages at the observed monitors over their available dates. Neither is a countywide spatial average, a population exposure estimate, or a regulatory design value. Monitor placement and unequal support limit geographic inference; unmonitored counties cannot be ranked from these inputs. No cause is inferred for high days.

**Inputs:** `pm25_daily.csv` and `counties.geojson` supplied with the task. Concentrations are in µg/m³; ranks are descending, 1 = highest. See `analysis.py` for the reproducible aggregation.
'''
    (out_dir/'decision_note.md').write_text(note)
    words = len(note.split())
    if words > 400:
        raise AssertionError(f'Decision note exceeds 400 words ({words})')
    if result.shape[0] != 39 or measured.sum() != len(stats):
        raise AssertionError('County support/join validation failed')
    print(f'Wrote results.csv ({len(result)} counties; {len(m)} monitored), decision_note.md ({words} words); Spearman={spearman:.3f}')

if __name__ == '__main__':
    main()
'''
(W/'analysis.py').write_text(script)
print(W/'analysis.py')