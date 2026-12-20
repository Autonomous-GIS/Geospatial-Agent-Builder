#!/usr/bin/env python3
"""King County PM2.5 monitoring geography screen using supplied local inputs.

Run: python analysis.py [optional-input-directory] [optional-output-directory]
Inputs are read-only. Outputs results.csv in output directory (default AGENT_WORKSPACE).
Buffers are sensitivity scenarios, not monitor influence zones or exposure surfaces.
"""
import os, sys
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.features import rasterize

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
RESULT = OUT / 'results.csv'
TARGET_GEOID = '53033'
TARGET_STATE, TARGET_COUNTY = 53, 33
PROJECTED = 'EPSG:32610'  # local metric CRS for King County distances
DEVELOPED_CODES = {21, 22, 23, 24}
RADII_KM = [2, 5, 10, 20]

rows = []
def emit(metric, value, unit, geography='King County', method='', caveat=''):
    rows.append(dict(metric=metric, value=value, unit=unit, geography=geography,
                     method=method, caveat=caveat))

# Supplied ACS estimate keyed to Census tract GEOID (no vintage metadata supplied).
acs = pd.read_csv(DATA / 'acs_wa.csv', dtype={'GEOID': str})
acs['GEOID'] = acs['GEOID'].str.zfill(11)
if acs.GEOID.duplicated().any():
    raise ValueError('ACS GEOID is not unique')
tracts = gpd.read_file(DATA / 'tracts_wa.gpkg')
tracts['GEOID'] = tracts['GEOID'].astype(str).str.zfill(11)
tracts = tracts.loc[tracts.GEOID.str.startswith(TARGET_GEOID)].copy()
tracts = tracts.merge(acs[['GEOID','total_population_est']], on='GEOID', how='left', validate='one_to_one')
if tracts.total_population_est.isna().any():
    raise ValueError('Missing tract population after GEOID join')
tracts['total_population_est'] = pd.to_numeric(tracts.total_population_est, errors='raise')
county = gpd.read_file(DATA / 'counties.geojson')
county = county.loc[county.GEOID.astype(str) == TARGET_GEOID]
if len(county) != 1 or len(tracts) == 0:
    raise ValueError('Expected one King County geometry and its tracts')
county_geom = county.to_crs(PROJECTED).geometry.iloc[0]
tracts_p = tracts.to_crs(PROJECTED).reset_index(drop=True)
tract_geoms = list(tracts_p.geometry)
pop = tracts_p.total_population_est.to_numpy(float)
populated = pop > 0
emit('tract_count', len(tracts_p), 'tracts', method='Census tract geometry count')
emit('populated_tract_count', int(populated.sum()), 'tracts', method='total_population_est > 0')
emit('county_population_estimate_sum', float(pop.sum()), 'people (ACS estimate)', method='sum of supplied tract estimates', caveat='Supplied estimate vintage is undocumented; not a 2024 population count.')

# Monitor records: retain the named county/year, separate site from POC series.
pm = pd.read_csv(DATA / 'pm25_daily.csv', parse_dates=['date_local'])
pm = pm.loc[(pm.state_fips == TARGET_STATE) & (pm.county_fips == TARGET_COUNTY) &
            (pm.date_local.dt.year == 2024)].copy()
if pm.empty:
    raise ValueError('No 2024 King County monitor records found')
# Different durations are not interchangeable. Only 24-hour formats contribute to
# daily support/summary; 1 HOUR records are deliberately excluded from daily metrics.
daily = pm.loc[pm.sample_duration.isin(['24 HOUR', '24-HR BLK AVG'])].copy()
# Group POC channels by physical site number and coordinate; don't count channels as sites.
site_table = (pm.groupby(['site_num','latitude','longitude'], as_index=False)
                .agg(record_rows=('date_local','size'), pocs=('poc','nunique')))
site_table = site_table.sort_values('site_num').reset_index(drop=True)
if site_table[['latitude','longitude']].duplicated().any():
    raise ValueError('Ambiguous monitor physical locations: duplicate coordinates across site IDs')
site_gdf = gpd.GeoDataFrame(site_table, geometry=gpd.points_from_xy(site_table.longitude, site_table.latitude), crs='EPSG:4326').to_crs(PROJECTED)
site_geoms = list(site_gdf.geometry)
site_ids = site_table.site_num.to_list()
if len(site_geoms) > 1:
    pairwise_km = [site_geoms[i].distance(site_geoms[j])/1000 for i in range(len(site_geoms)) for j in range(i+1, len(site_geoms))]
    emit('monitor_site_max_pairwise_separation', float(max(pairwise_km)), 'km', method='maximum straight-line distance among physical monitoring sites', caveat='Shows site-network spatial extent only; not representativeness.')
emit('physical_monitor_site_count', len(site_table), 'sites', method='unique site_num and coordinates; POCs combined')
emit('monitor_poc_series_count', int(pm[['site_num','poc']].drop_duplicates().shape[0]), 'site-POC series', method='distinct site_num × POC', caveat='POC series at a common physical site are not independent geographic locations.')
emit('monitor_daily_support_duration_records', len(daily), 'records', method='24 HOUR or 24-HR BLK AVG only', caveat='Other sample durations (including 1 HOUR) excluded from daily support.')
emit('monitor_1_hour_records_excluded', int((pm.sample_duration == '1 HOUR').sum()), 'records', method='records with sample_duration == 1 HOUR')

# Unique physical site-days prevent multiple POCs/durations inflating completeness.
site_days = daily[['site_num','date_local']].drop_duplicates().groupby('site_num').date_local.nunique()
for _, s in site_table.iterrows():
    sid = s.site_num
    sd = int(site_days.get(sid, 0))
    emit('site_daily_support_days_2024', sd, 'days', geography=f'site_num={sid}',
         method='unique dates with 24-hour sample duration', caveat='Daily temporal coverage, not spatial coverage or population representativeness.')
# Descriptive site readings using block-average 24h records, summarized within site-day.
block = daily.loc[daily.sample_duration == '24-HR BLK AVG']
if not block.empty:
    site_day_mean = block.groupby(['site_num','date_local']).pm25_daily_mean.mean().reset_index()
    for sid, group in site_day_mean.groupby('site_num'):
        emit('site_2024_mean_24h_block_average', float(group.pm25_daily_mean.mean()), 'µg/m³',
             geography=f'site_num={sid}', method='arithmetic mean of available site-day 24-HR BLK AVG values',
             caveat=f'{group.date_local.nunique()} measured days; monitor-site statistic, not resident exposure.')

# Internal points are more suitable tract representatives than geometric centroids,
# but remain proxies rather than locations of tract residents.
internal = gpd.GeoDataFrame(tracts[['GEOID','INTPTLON','INTPTLAT']].copy(),
    geometry=gpd.points_from_xy(tracts.INTPTLON.astype(float), tracts.INTPTLAT.astype(float)), crs='EPSG:4326').to_crs(PROJECTED)
# Ensure each point row follows the matching tract order/GEOID.
internal = internal.set_index('GEOID').loc[tracts_p.GEOID].reset_index()
point_dist_km = np.vstack([internal.geometry.apply(lambda p: p.distance(s)).to_numpy() for s in site_geoms]).min(axis=0) / 1000
# true polygon-to-site minimum distance captures overlap; it does not allocate population.
poly_dist_km = np.vstack([[g.distance(s) for s in site_geoms] for g in tract_geoms]).min(axis=1) / 1000
emit('internal_point_nearest_monitor_distance_median', float(np.median(point_dist_km[populated])), 'km', method='Census internal-point-to-nearest physical site Euclidean distance', caveat='Tract proxy point, not distance for each resident.')
emit('internal_point_nearest_monitor_distance_population_weighted_mean', float(np.average(point_dist_km, weights=pop)), 'km', method='population-estimate weighted tract internal-point distances', caveat='Weights attach tract population to one representative point; not resident-level distances.')
emit('tract_polygon_nearest_monitor_distance_median', float(np.median(poly_dist_km)), 'km', method='minimum Euclidean distance from tract polygon to physical site')

# NLCD-style categorical raster: calculate count fractions from valid 30m pixels.
with rasterio.open(DATA / 'landcover_wa.tif') as src:
    raster_crs = src.crs
    county_r = gpd.GeoSeries([county_geom], crs=PROJECTED).to_crs(raster_crs).iloc[0]
    tracts_r = tracts_p.to_crs(raster_crs)
    # Crop to King County extent; outside-county and nodata cells excluded.
    arr, transform = mask(src, [county_r.__geo_interface__], crop=True, filled=True, nodata=src.nodata)
    lc = arr[0]
    valid = (lc != src.nodata) & (lc != 0)
    dev = np.isin(lc, list(DEVELOPED_CODES))
    county_valid = int(valid.sum())
    county_developed = int((valid & dev).sum())
    if county_valid == 0:
        raise ValueError('No valid land-cover raster cells in county')
    county_dev_fraction = county_developed / county_valid
    emit('developed_land_fraction', county_dev_fraction, 'fraction of valid raster pixels',
         method='classes 21-24 / valid raster pixels within King County; pixel-center mask',
         caveat='Land-cover context only; raster vintage/source metadata not supplied, not an emissions/exposure model.')
    # Assign each cropped raster cell center to a tract, then summarize each tract.
    zones = rasterize(((geom, i+1) for i, geom in enumerate(tracts_r.geometry)),
                      out_shape=lc.shape, transform=transform, fill=0, dtype='int32', all_touched=False)
    maxzone = len(tracts_r)
    valid_zone = valid & (zones > 0)
    n_all = np.bincount(zones[valid_zone], minlength=maxzone+1)
    n_dev = np.bincount(zones[valid_zone & dev], minlength=maxzone+1)
    tract_landfrac = np.divide(n_dev[1:], n_all[1:], out=np.full(maxzone, np.nan), where=n_all[1:] > 0)
    # report developed raster fractions for tracts in point-distance bands
    for label, maskdist in [('within_5km', point_dist_km <= 5), ('over_5_to_10km', (point_dist_km > 5) & (point_dist_km <= 10)), ('over_10km', point_dist_km > 10)]:
        idx = np.where(maskdist & populated & np.isfinite(tract_landfrac))[0]
        if len(idx):
            weighted = np.average(tract_landfrac[idx], weights=pop[idx])
            emit('tract_developed_fraction_population_weighted', float(weighted), 'fraction of valid pixels',
                 geography=label, method='population-weighted tract NLCD class fraction, groups by internal-point distance to nearest monitor',
                 caveat=f'{len(idx)} populated tracts; population distributed uniformly only as tract weights, not mapped residences.')

# Proximity sensitivity: no radius is asserted as scientifically fixed.
for radius in RADII_KM:
    buffer_union = gpd.GeoSeries(site_geoms, crs=PROJECTED).buffer(radius*1000).unary_union
    point_near = np.array([buffer_union.covers(p) for p in internal.geometry])
    any_overlap = np.array([g.intersects(buffer_union) for g in tract_geoms])
    fully_inside = np.array([buffer_union.covers(g) for g in tract_geoms])
    emit(f'internal_point_tracts_within_{radius}km', int((point_near & populated).sum()), 'populated tracts',
         method='Census internal point within union of Euclidean monitor buffers', caveat='Representative-point count is not resident count.')
    pop_proxy = float(pop[point_near].sum())
    emit(f'internal_point_population_proxy_within_{radius}km', pop_proxy, 'people (ACS estimate)',
         method='sum tract population for tracts whose Census internal point falls in union of buffers',
         caveat='Assigns every tract resident to its internal point; geographic proxy only, not observed population or exposure.')
    emit(f'internal_point_population_proxy_share_within_{radius}km', pop_proxy/float(pop.sum()), 'fraction of county population estimate',
         method='internal-point population proxy / county tract population estimate', caveat='Not resident-level coverage.')
    emit(f'tracts_intersecting_{radius}km_buffers', int((any_overlap & populated).sum()), 'populated tracts',
         method='tract polygon intersects union of monitor buffers', caveat='Any intersection does not mean the tract or its residents are covered.')
    emit(f'tracts_fully_within_{radius}km_buffers', int((fully_inside & populated).sum()), 'populated tracts', method='tract polygon covered by union of buffers')
    # All-or-none tract location bounds, assuming tract populations lie somewhere within their own tract.
    lower = float(pop[fully_inside].sum())
    upper = float(pop[any_overlap].sum())
    emit(f'tract_geography_population_lower_bound_{radius}km', lower, 'people (ACS estimate)',
         method='sum populations of tracts wholly inside union; all/none tract-geography lower bound',
         caveat='Not a measured resident count; no within-tract residential locations available.')
    emit(f'tract_geography_population_upper_bound_{radius}km', upper, 'people (ACS estimate)',
         method='sum populations of all tracts intersecting union; all/none tract-geography upper bound',
         caveat='Not a measured resident count; tract overlap can include unpopulated land.')
    # Raster-developed share in the spatial union of monitoring-site buffers.
    land_buffer = buffer_union.intersection(county_geom)
    bu_r = gpd.GeoSeries([land_buffer], crs=PROJECTED).to_crs(raster_crs).iloc[0]
    with rasterio.open(DATA / 'landcover_wa.tif') as src:
        ba, _ = mask(src, [bu_r.__geo_interface__], crop=True, filled=True, nodata=src.nodata)
        x = ba[0]
        ok = (x != src.nodata) & (x != 0)
        if ok.sum():
            frac = float((ok & np.isin(x, list(DEVELOPED_CODES))).sum() / ok.sum())
            emit(f'developed_land_fraction_within_{radius}km_site_buffers', frac, 'fraction of valid raster pixels',
                 method='class codes 21-24 within union of site-centered buffers clipped to King County; pixel-center mask',
                 caveat='Buffer is a sensitivity geography, not a scientifically established influence area; buffer clipped to King County; land cover is not exposure.')

# Include site coordinates and daily temporal support in the deliverable.
for i, s in site_table.iterrows():
    emit('monitor_site_latitude', float(s.latitude), 'decimal degrees', geography=f"site_num={s.site_num}", method='supplied monitoring record coordinates')
    emit('monitor_site_longitude', float(s.longitude), 'decimal degrees', geography=f"site_num={s.site_num}", method='supplied monitoring record coordinates')

out = pd.DataFrame(rows)
out.to_csv(RESULT, index=False)
# Output validation gates.
assert len(site_table) == int(pm[['site_num','latitude','longitude']].drop_duplicates().shape[0])
assert np.all((tract_landfrac[np.isfinite(tract_landfrac)] >= 0) & (tract_landfrac[np.isfinite(tract_landfrac)] <= 1))
assert 0 <= county_dev_fraction <= 1
for r in RADII_KM:
    lower = out.loc[out.metric == f'tract_geography_population_lower_bound_{r}km','value'].iloc[0]
    upper = out.loc[out.metric == f'tract_geography_population_upper_bound_{r}km','value'].iloc[0]
    proxy = out.loc[out.metric == f'internal_point_population_proxy_within_{r}km','value'].iloc[0]
    assert lower <= upper <= pop.sum() + 1e-5
    assert 0 <= proxy <= pop.sum() + 1e-5
print(f'Wrote {RESULT} ({len(out)} metrics); sites={len(site_table)}, populated_tracts={int(populated.sum())}, population={pop.sum():.0f}')
