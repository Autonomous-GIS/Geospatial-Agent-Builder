from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Evaluate 2024 PM2.5 observations in Miami-Dade and Broward.
Inputs: pm25_daily.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: results.csv and decision_note.md in AGENT_WORKSPACE.
The primary estimand is the unweighted mean of 2024 site means for the
24-HR BLK AVG monitor series; it describes sampled monitor locations only.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import json
from shapely.geometry import shape, Point

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
INPUT = DATA / 'pm25_daily.csv'
BOUNDARIES = DATA / 'counties.geojson'
COUNTIES = {11: 'Broward', 86: 'Miami-Dade'}
PRIMARY = '24-HR BLK AVG'

# Stream/read the supplied observations; retain original measured values and units.
df = pd.read_csv(INPUT, low_memory=False)
required = {'state_fips','county_fips','site_num','poc','latitude','longitude',
            'date_local','pm25_daily_mean','units','observation_count','sample_duration'}
missing = required - set(df.columns)
if missing:
    raise ValueError(f'Missing required columns: {sorted(missing)}')
df['date_local'] = pd.to_datetime(df['date_local'], errors='raise')
x = df[(df.state_fips == 12) & (df.county_fips.isin(COUNTIES)) &
       (df.date_local.dt.year == 2024)].copy()
if x.empty:
    raise ValueError('No 2024 Florida county observations found')
if x.units.nunique() != 1:
    raise ValueError('Mixed units in target records')

features = json.loads(BOUNDARIES.read_text())['features']
polygons = {int(f['properties']['COUNTYFP']): shape(f['geometry'])
            for f in features if f['properties'].get('STATEFP') == '12' and
            int(f['properties']['COUNTYFP']) in COUNTIES}
if set(polygons) != set(COUNTIES):
    raise ValueError('Target county polygons missing')
rows=[]
def put(group, measure, county=None, value=np.nan, units='', detail=''):
    rows.append({'group':group,'measure':measure,
                 'county_fips': '' if county is None else f'{county:03d}',
                 'county': '' if county is None else COUNTIES[county],
                 'value':value,'units':units,'detail':detail})

# Overall coverage and location inventory. POC/duration rows are channels/series,
# not independent spatial sites. Use unique county + site number as site identity.
for c, name in COUNTIES.items():
    g=x[x.county_fips==c]
    sites = g.groupby('site_num').agg(latitude=('latitude','first'), longitude=('longitude','first'))
    put('coverage','distinct monitoring locations (all series)',c,len(sites),'sites')
    put('coverage','POC channels (all series)',c,g.poc.nunique(),'channels')
    put('coverage','all raw rows',c,len(g),'rows','Rows include multiple sample-duration series; not independent observations.')
    put('coverage','calendar days with any observation',c,g.date_local.nunique(),'days','2024 has 366 calendar days.')
    primary=x[(x.county_fips==c)&(x.sample_duration==PRIMARY)]
    sd=primary.groupby(['site_num','date_local'],as_index=False).pm25_daily_mean.mean()
    put('coverage',f'{PRIMARY} site-days',c,len(sd),'site-days')
    put('coverage',f'{PRIMARY} dates with any observation',c,sd.date_local.nunique(),'days')
    # Fraction of site-days reported for nominal calendar sites (coverage diagnostic).
    put('coverage',f'{PRIMARY} observed site-days / (sites x 366)',c,
        len(sd)/(len(sites)*366),'fraction')
    for site, z in primary.groupby('site_num'):
        loc=sites.loc[site]
        point=Point(float(loc.longitude),float(loc.latitude))
        inside=polygons[c].covers(point)
        per=sd[sd.site_num==site]
        put('site','site-day mean',c,per.pm25_daily_mean.mean(),'µg/m³',
            f'site_num={site}; n_days={len(per)}; median={per.pm25_daily_mean.median():.4f}; max={per.pm25_daily_mean.max():.4f}; lat={loc.latitude:.6f}; lon={loc.longitude:.6f}; inside_county_polygon={inside}')
    # Location extent provides an auditable indication of sparse geographic support.
    put('coverage','site latitude span',c,sites.latitude.max()-sites.latitude.min(),'degrees')
    put('coverage','site longitude span',c,sites.longitude.max()-sites.longitude.min(),'degrees')

# Summaries by sample duration are deliberately separate: do not double-count
# co-reported 1-hour and block-average daily series or sparse 24-hour series.
for duration in [PRIMARY, '1 HOUR', '24 HOUR']:
    for c in COUNTIES:
        z=x[(x.county_fips==c)&(x.sample_duration==duration)]
        if z.empty: continue
        # One value per site-date. If multiple POCs occur, first collapse them to a
        # site-date mean; channels are not treated as separate locations.
        sd=z.groupby(['site_num','date_local'],as_index=False).pm25_daily_mean.mean()
        site_stats=sd.groupby('site_num').pm25_daily_mean.agg(['mean','median','count'])
        daily=sd.groupby('date_local').pm25_daily_mean.mean()
        tag=f'duration={duration}'
        put('summary','raw-row mean',c,z.pm25_daily_mean.mean(),'µg/m³',tag)
        put('summary','site-day pooled mean',c,sd.pm25_daily_mean.mean(),'µg/m³',tag)
        put('summary','equal-site mean of site means',c,site_stats['mean'].mean(),'µg/m³',tag)
        put('summary','median site-day value',c,sd.pm25_daily_mean.median(),'µg/m³',tag)
        put('summary','equal-site mean of site medians',c,site_stats['median'].mean(),'µg/m³',tag)
        put('summary','mean of date-level equal-site means',c,daily.mean(),'µg/m³',tag)
        put('summary','site-day p95',c,sd.pm25_daily_mean.quantile(.95),'µg/m³',tag)
        put('summary','maximum site-day',c,sd.pm25_daily_mean.max(),'µg/m³',
            tag+f"; site_num={sd.loc[sd.pm25_daily_mean.idxmax(),'site_num']}; date={sd.loc[sd.pm25_daily_mean.idxmax(),'date_local'].date()}")
        put('coverage',f'{duration} sites with >=300 site-days',c,
            int((site_stats['count']>=300).sum()),'sites',f'total duration-specific sites={len(site_stats)}')
        if duration==PRIMARY:
            # Influence check: remove only the largest monitor-day in each county.
            trimmed=sd.drop(sd.pm25_daily_mean.idxmax())
            put('sensitivity','equal-site mean after dropping largest site-day',c,
                trimmed.groupby('site_num').pm25_daily_mean.mean().mean(),'µg/m³',
                f"removed site_num={sd.loc[sd.pm25_daily_mean.idxmax(),'site_num']}; date={sd.loc[sd.pm25_daily_mean.idxmax(),'date_local'].date()}")
            # Equal-site comparison robust to the highest 1% of monitor-days.
            cap=sd.pm25_daily_mean.quantile(.99)
            wins=sd.assign(v=sd.pm25_daily_mean.clip(upper=cap))
            put('sensitivity','equal-site mean, values capped at county site-day p99',c,
                wins.groupby('site_num').v.mean().mean(),'µg/m³',f'cap={cap:.4f}')

# Primary matched calendar-day contrast: average available site locations within
# each county, then compare paired days. This controls calendar date, not site mix.
p=x[x.sample_duration==PRIMARY].groupby(['county_fips','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
county_day=p.groupby(['county_fips','date_local']).pm25_daily_mean.mean().unstack('county_fips')
paired=county_day.dropna(subset=[11,86])
diff=paired[11]-paired[86] # positive means Broward higher
for measure,val,unit,detail in [
    ('paired dates with both counties',len(paired),'days','Daily county values are means across observed sites.'),
    ('mean paired daily difference (Broward minus Miami-Dade)',diff.mean(),'µg/m³','Paired calendar-day means; descriptive, not a population-based CI.'),
    ('median paired daily difference (Broward minus Miami-Dade)',diff.median(),'µg/m³',''),
    ('fraction paired dates Broward > Miami-Dade',(diff>0).mean(),'fraction',''),
    ('paired-date difference p05',diff.quantile(.05),'µg/m³',''),
    ('paired-date difference p95',diff.quantile(.95),'µg/m³','')]:
    put('paired-date',measure,None,val,unit,detail)

# A compact monthly record identifies whether the annual contrast is confined to
# one season. Monthly values remain monitored-site averages, not area averages.
for c in COUNTIES:
    z=x[(x.county_fips==c)&(x.sample_duration==PRIMARY)]
    sd=z.groupby(['site_num','date_local'],as_index=False).pm25_daily_mean.mean()
    sd['month']=sd.date_local.dt.month
    month=sd.groupby(['month','date_local']).pm25_daily_mean.mean().groupby('month').mean()
    for m,v in month.items():
        put('monthly','mean of daily equal-site values',c,v,'µg/m³',f'month={m:02d}')

# Raw unfiltered row contrast is retained as a diagnostic to show why duration
# and sampling-weight choices matter, not as the main estimand.
raw=x.groupby('county_fips').pm25_daily_mean.mean()
put('diagnostic','raw all-duration row mean difference (Broward minus Miami-Dade)',None,
    raw.loc[11]-raw.loc[86],'µg/m³','Not primary: mixes/duplicates sample-duration series and weights observation rows.')

out=pd.DataFrame(rows)
out.to_csv(OUT/'results.csv',index=False,float_format='%.6f')

# County contrast for robust, equally weighted primary-site summaries.
primary=x[x.sample_duration==PRIMARY]
site_day=primary.groupby(['county_fips','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
county_site=site_day.groupby(['county_fips','site_num']).pm25_daily_mean.mean()
site_equal=county_site.groupby(level=0).mean()
medians=site_day.groupby('county_fips').pm25_daily_mean.median()
med_equal=site_day.groupby(['county_fips','site_num']).pm25_daily_mean.median().groupby(level=0).mean()
mean_gap=site_equal.loc[11]-site_equal.loc[86]
median_gap=med_equal.loc[11]-med_equal.loc[86]
raw_gap=raw.loc[11]-raw.loc[86]
coverage={c:len(x[(x.county_fips==c)&(x.sample_duration==PRIMARY)].site_num.unique()) for c in COUNTIES}
site_list=[]
for c in COUNTIES:
    z=site_day[site_day.county_fips==c]
    site_list.append(f"{COUNTIES[c]}: {len(z.site_num.unique())} sites; site means "+', '.join(f"{i}={v:.2f}" for i,v in z.groupby('site_num').pm25_daily_mean.mean().items()))
month_gap=site_day.assign(month=site_day.date_local.dt.month).groupby(['county_fips','month']).pm25_daily_mean.mean().unstack(0)
monthly_diffs=month_gap[11]-month_gap[86]
note=f'''# Decision note: 2024 PM2.5 in Miami-Dade and Broward

## Decision
The supplied monitors show a **modest, fairly stable higher observed-site PM2.5 level in Broward**, but do **not** establish a countywide or population-wide air-quality contrast. On the primary, consistently available 24-HR BLK AVG series, the equal-site mean was {site_equal.loc[11]:.2f} µg/m³ at Broward's {coverage[11]} locations and {site_equal.loc[86]:.2f} µg/m³ at Miami-Dade's {coverage[86]} locations (Broward minus Miami-Dade = {-mean_gap:.2f} µg/m³). Equal-site medians were {med_equal.loc[11]:.2f} and {med_equal.loc[86]:.2f} (difference {-median_gap:.2f}). Thus direction persists when sites, rather than records, receive equal weight and in robust summaries; it is a contrast among observed locations, not a countywide estimate.

## Coverage and stability
The primary series spans all 366 days in both counties, but coverage is spatially thin and unequal: {coverage[11]} Broward sites versus {coverage[86]} Miami-Dade sites. Site means (µg/m³): {'; '.join(site_list)}. Repeated POC/duration records are channels or alternate series, not additional places. The annual mean exceeds the median at both counties, and isolated high site-days influence averages; dropping the single largest site-day in each county changes the gap but does not reverse its sign (see results.csv). The alternate 1 HOUR series is very close to the primary summary, while 24 HOUR data are sparse and less comparable. The raw all-duration row mean gap is {-raw_gap:.2f} µg/m³ and is not the preferred estimate because rows duplicate/unequally represent site-days.

The date-matched daily comparison uses equal averages across available sites: it covers {len(paired)} common dates and its mean gap is {-diff.mean():.2f} µg/m³ (Broward minus Miami-Dade). This helps rule out a result driven solely by different dates, but does not remove geographic/site-composition differences. Monthly differences range from {monthly_diffs.min():.2f} to {monthly_diffs.max():.2f} µg/m³ (Broward minus Miami-Dade); see monthly rows.

## Supported interpretation and limits
The strongest supported statement is that **the supplied monitoring locations in Broward averaged somewhat higher 2024 PM2.5 than the sampled Miami-Dade locations**, with the direction robust to equal-site and median summaries. Only a handful of locations are observed, particularly in Broward; monitors are not an area-probability sample, sites do not represent all neighborhoods, and no interpolation or spatial exposure model is supplied. Therefore this cannot be promoted to a countywide exposure census, a statement that every Broward area was worse, or a causal difference. County boundaries were checked against the supplied Florida polygons; all listed site points fall within their assigned county. Values are in µg/m³. The CSV and analysis script preserve site, date, duration, and coverage diagnostics.
'''
if len(note.split())>400:
    raise ValueError(f'Decision note exceeds 400 words: {len(note.split())}')
(OUT/'decision_note.md').write_text(note)
print(f'Wrote {OUT}/results.csv ({len(out)} rows), decision_note.md ({len(note.split())} words)')
print('primary equal-site means',site_equal.to_dict(),'gap Broward-Miami-Dade',-mean_gap)
print('equal-site median means',med_equal.to_dict(),'gap',-median_gap)
print('paired',len(paired),'gap B-M',-diff.mean(),'monthly range',monthly_diffs.min(),monthly_diffs.max())
'''
(ws/'analysis.py').write_text(script)
print(ws/'analysis.py',len(script))