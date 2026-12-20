#!/usr/bin/env python3
"""King County 2024 PM2.5 monitoring geography screening analysis.

Inputs are read-only under AGENT_DATA_DIR; outputs are written to AGENT_WORKSPACE.
Distances use NAD83 / Conus Albers (EPSG:5070). Population is ACS tract-level,
not point-located. NLCD-style raster codes 21-24 are treated as developed.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
YEAR = 2024
DAYS_IN_YEAR = 366  # 2024 is a leap year
COUNTY_GEOID = '53033'
DEVELOPED_CODES = {21, 22, 23, 24}

# Monitoring records: retain all POCs for accounting, but spatially collapse to
# physical locations using station number and coordinates. Never treat repeated
# POCs on a day as independent site-days.
pm = pd.read_csv(DATA/'pm25_daily.csv', parse_dates=['date_local'])
for c in ('state_fips', 'county_fips'):
    pm[c] = pm[c].astype(str).str.zfill(2 if c == 'state_fips' else 3)
king_pm = pm[(pm.state_fips == '53') & (pm.county_fips == '033') &
             (pm.date_local.dt.year == YEAR)].copy()
if king_pm.empty:
    raise ValueError('No 2024 King County PM2.5 rows found')
if king_pm.pm25_daily_mean.isna().any():
    raise ValueError('Missing 2024 King County PM2.5 measurement values')
if king_pm.units.nunique(dropna=False) != 1:
    raise ValueError('Unexpected mixture/missing units in 2024 King County records')
if king_pm.sample_duration.isna().any():
    raise ValueError('Missing sample duration in 2024 King County records')
site_summary = (king_pm.groupby(['site_num','latitude','longitude'], as_index=False)
    .agg(pm_rows_2024=('date_local','size'), site_days_2024=('date_local','nunique')))
site_summary['coverage_pct'] = site_summary.site_days_2024 / DAYS_IN_YEAR * 100
sites = gpd.GeoDataFrame(site_summary,
    geometry=gpd.points_from_xy(site_summary.longitude, site_summary.latitude),
    crs='EPSG:4326').to_crs('EPSG:5070')

# King County census tracts and provided ACS estimates; enforce one-to-one GEOID join.
tracts = gpd.read_file(DATA/'tracts_wa.gpkg').to_crs('EPSG:5070')
tracts['GEOID'] = tracts.GEOID.astype(str).str.zfill(11)
tracts = tracts[tracts.GEOID.str.startswith(COUNTY_GEOID)].copy()
acs = pd.read_csv(DATA/'acs_wa.csv', dtype={'GEOID':str})
acs['GEOID'] = acs.GEOID.str.zfill(11)
acs = acs[acs.GEOID.str.startswith(COUNTY_GEOID)]
tracts = tracts.merge(acs[['GEOID','total_population_est']], on='GEOID',
                      how='left', validate='one_to_one')
if tracts.total_population_est.isna().any():
    raise ValueError('Missing ACS population for King County tract(s)')
tracts['population_est'] = tracts.total_population_est
tracts['populated'] = tracts.population_est > 0

# Which tract contains each monitor; population total of these tracts is contextual
# only (not the number of people observed/exposed at the monitor).
join = gpd.sjoin(sites, tracts[['GEOID','population_est','geometry']],
                 how='left', predicate='within')
if join.GEOID.isna().any():
    raise ValueError('A monitor did not fall inside a King County tract')
site_summary = site_summary.merge(join[['site_num','GEOID','population_est']],
                                  on='site_num', validate='one_to_one')

# Distances from tract geometric centroids to nearest monitor: a reproducible
# tract-representative proxy, explicitly not a resident-level location measure.
centroids = tracts.geometry.centroid
site_xy = np.array([(p.x,p.y) for p in sites.geometry])
tract_xy = np.array([(p.x,p.y) for p in centroids])
dmat = np.sqrt(((tract_xy[:,None,:]-site_xy[None,:,:])**2).sum(axis=2)) / 1000
tracts['nearest_site_centroid_km'] = dmat.min(axis=1)
tracts['nearest_site_num'] = site_summary.site_num.to_numpy()[dmat.argmin(axis=1)]

# Zonal developed-land context. Each raster pixel is assigned by its center to a
# tract (all_touched=False); pixel counts approximate land-area proportions.
with rasterio.open(DATA/'landcover_wa.tif') as src:
    tx = tracts.to_crs(src.crs)
    counts = []
    for geom in tx.geometry:
        arr, _ = mask(src, [geom], crop=True, filled=False, all_touched=False)
        vals = arr[0].compressed()
        counts.append((len(vals), int(np.isin(vals, list(DEVELOPED_CODES)).sum())))
    tracts['raster_pixels_sampled'] = [x[0] for x in counts]
    tracts['developed_pixels'] = [x[1] for x in counts]
    tracts['developed_land_pct'] = np.where(
        tracts.raster_pixels_sampled > 0,
        100*tracts.developed_pixels/tracts.raster_pixels_sampled, np.nan)
    site_lc = [int(v[0]) for v in src.sample(
        [(p.x,p.y) for p in sites.to_crs(src.crs).geometry])]
site_summary['landcover_code_at_site'] = site_lc
site_summary['site_cell_is_developed'] = [v in DEVELOPED_CODES for v in site_lc]

# Validation gates.
assert len(sites) == 4, f'Expected four 2024 physical sites; found {len(sites)}'
assert tracts.GEOID.nunique() == len(tracts) and len(tracts) == 495
assert (tracts.raster_pixels_sampled > 0).all()
assert site_summary.GEOID.nunique() == len(site_summary)
assert site_summary.site_cell_is_developed.all()

# Long-form, machine-readable results. Summary records, site-specific rows, and
# all tract-level records preserve the unit and interpretation of every metric.
rows = []
def add(scope, metric, value, unit, notes, geoid='', site_num=''):
    site_row = site_summary[site_summary.site_num == site_num] if site_num != '' else None
    lat = float(site_row.latitude.iloc[0]) if site_row is not None and len(site_row) else ''
    lon = float(site_row.longitude.iloc[0]) if site_row is not None and len(site_row) else ''
    rows.append(dict(record_type=scope, tract_geoid=geoid, site_num=site_num,
                     latitude=lat, longitude=lon, metric=metric, value=value,
                     unit=unit, notes=notes))
pop = tracts.population_est.astype(float)
total_pop = float(pop.sum())
add('summary','King County tract population estimate',total_pop,'persons',
    'Sum of supplied ACS tract estimates; ACS vintage not stated in input.')
add('summary','King County tracts',len(tracts),'tracts','Tracts selected by GEOID prefix 53033.')
add('summary','Populated King County tracts',int(tracts.populated.sum()),'tracts',
    'Population estimate > 0.')
add('summary','2024 PM2.5 physical monitoring locations',len(sites),'locations',
    'Distinct site_num and coordinates; King County FIPS 53033.')
add('summary','2024 PM2.5 raw rows with nonmissing value',int(king_pm.pm25_daily_mean.notna().sum()),'rows',
    f"All input rows have values; units: {king_pm.units.iloc[0]}; multiple POCs/records at physical sites.")
add('summary','2024 PM2.5 sample duration categories',', '.join(sorted(king_pm.sample_duration.unique())),'as reported',
    'Mixed durations; calendar-date presence is not a 24-hour completeness measure.')
add('summary','2024 PM2.5 raw rows',len(king_pm),'rows',
    'Includes multiple POCs/records at a physical site; not unique location-dates.')
add('summary','2024 unique physical-location dates with a record',int(site_summary.site_days_2024.sum()),'location-dates',
    'Sum of distinct local dates across POCs; a record on a date does not establish 24-hour completeness.')
add('summary','Median populated-tract centroid distance to nearest site',
    float(tracts.loc[tracts.populated,'nearest_site_centroid_km'].median()),'km',
    'Geometric centroid proxy; not a distance from each resident.')
add('summary','Population-weighted mean tract-centroid distance',
    float(np.average(tracts.nearest_site_centroid_km,weights=pop)),'km',
    'Tract population assigned to its geometric centroid; descriptive proxy only.')
for radius in (5,10,20,30):
    selected = tracts.populated & (tracts.nearest_site_centroid_km <= radius)
    pop_in = float(pop[selected].sum())
    add('summary',f'Population in tracts with centroid <= {radius} km from a site',
        pop_in,'persons',f'{pop_in/total_pop*100:.2f}% of supplied tract population; centroid assignment proxy.')
    add('summary',f'Population share, tract centroid <= {radius} km',
        pop_in/total_pop*100,'percent','Population weighted by tract total; not residents geolocated within radius.')
contained = site_summary.GEOID.nunique()
contained_pop = float(site_summary.drop_duplicates('GEOID').population_est.sum())
add('summary','Distinct tracts containing monitoring locations',contained,'tracts',
    'Point-in-polygon; not a population coverage measure.')
add('summary','Population of monitor-containing tracts',contained_pop,'persons',
    'Sum of whole-tract estimates for tracts containing a site; not number near the monitor.')
validpix = int(tracts.raster_pixels_sampled.sum())
devpix = int(tracts.developed_pixels.sum())
add('summary','Developed raster pixels / all tract raster pixels',devpix/validpix*100,'percent',
    'Pixel-count/area-weighted; raster classes 21-24; pixel-center tract assignment.')
add('summary','Population-weighted mean tract developed-land share',
    float(np.average(tracts.developed_land_pct,weights=pop)),'percent',
    'Weighted mean of tract land-cover shares, NOT fraction of people living on developed pixels.')
add('summary','Monitor locations with developed class at sampled raster pixel',
    int(site_summary.site_cell_is_developed.sum()),'of 4 locations',
    'Site point sampled in input raster; classes 21-24 interpreted as developed.')
# Distinct monitor spacing.
from itertools import combinations
pairs=[]
for i,j in combinations(range(len(sites)),2):
    pairs.append(float(sites.geometry.iloc[i].distance(sites.geometry.iloc[j])/1000))
add('summary','Monitor pairwise separation: minimum',min(pairs),'km','Euclidean distance in EPSG:5070.')
add('summary','Monitor pairwise separation: maximum',max(pairs),'km','Euclidean distance in EPSG:5070.')

for _, s in site_summary.iterrows():
    for metric,col,unit,note in [
        ('Raw 2024 PM2.5 rows','pm_rows_2024','rows','All POCs at physical location.'),
        ('Unique 2024 local dates with a record','site_days_2024','dates','Distinct local dates across POCs.'),
        ('Calendar-date presence','coverage_pct','percent','Dates with >=1 record / 366; not 24-hour completeness; sample_duration varies.'),
        ('Containing tract population estimate','population_est','persons','Whole-tract ACS estimate; not count of residents exposed.'),
        ('Land-cover class sampled at site','landcover_code_at_site','NLCD-style code','Code as present in input raster.'),
    ]:
        add('site',metric,s[col],unit,note,geoid=s.GEOID,site_num=s.site_num)
for _, t in tracts.iterrows():
    add('tract','Population estimate',t.population_est,'persons',
        'Supplied tract-level ACS estimate; not within-tract resident coordinates.',geoid=t.GEOID)
    add('tract','Nearest site to tract geometric centroid',t.nearest_site_centroid_km,'km',
        f"Nearest site_num {int(t.nearest_site_num)}; centroid distance is a tract proxy.",geoid=t.GEOID)
    add('tract','Developed land share',t.developed_land_pct,'percent',
        f"{int(t.developed_pixels)} of {int(t.raster_pixels_sampled)} pixel centers; classes 21-24.",geoid=t.GEOID)

out = OUT/'results.csv'
pd.DataFrame(rows).to_csv(out,index=False)
print(f'Wrote {out} ({len(rows)} rows)')
print(f"sites={len(sites)}, tract_population={total_pop:.0f}, tracts={len(tracts)}")
print(f"pop share centroid <=5/10/20/30 km: " + ', '.join(f"{100*pop[tracts.nearest_site_centroid_km<=r].sum()/total_pop:.1f}%" for r in (5,10,20,30)))
print(f"developed_pixels={devpix}/{validpix} ({100*devpix/validpix:.2f}%), site classes={site_lc}")
print('site dates:',site_summary[['site_num','pm_rows_2024','site_days_2024','coverage_pct','GEOID']].to_dict('records'))
