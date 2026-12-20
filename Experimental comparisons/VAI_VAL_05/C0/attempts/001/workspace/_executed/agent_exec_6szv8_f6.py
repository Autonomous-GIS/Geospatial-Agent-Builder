import os, textwrap
W=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Quantify the geography of 2024 King County PM2.5 monitors.

Inputs are read-only under AGENT_DATA_DIR; outputs results.csv and decision_note.md
are written under AGENT_WORKSPACE. Geographic proximity is not exposure estimation.
"""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry import mapping
from shapely.ops import unary_union
from scipy.spatial.distance import cdist

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
COUNTY = '033'
STATE = '53'
PROJECTED = 'EPSG:5070'  # CONUS Albers; distances/areas in metres
RADII_KM = (1, 5, 10)
DEVELOPED_NLCD = {21, 22, 23, 24}  # developed open space through high intensity

# Census tract boundaries and ACS population estimates
tracts = gpd.read_file(DATA / 'tracts_wa.gpkg')
tracts = tracts[(tracts.STATEFP.astype(str).str.zfill(2) == STATE) &
                (tracts.COUNTYFP.astype(str).str.zfill(3) == COUNTY)].copy()
acs = pd.read_csv(DATA / 'acs_wa.csv', dtype={'GEOID': str})
acs['GEOID'] = acs.GEOID.astype(str).str.zfill(11)
tracts['GEOID'] = tracts.GEOID.astype(str).str.zfill(11)
tracts = tracts.merge(acs[['GEOID', 'total_population_est']], on='GEOID', how='left', validate='one_to_one')
tracts['total_population_est'] = pd.to_numeric(tracts.total_population_est, errors='coerce').fillna(0).clip(lower=0)
tracts = tracts.to_crs(PROJECTED)
tracts['centroid'] = tracts.geometry.centroid
tract_pts = gpd.GeoDataFrame(tracts.drop(columns='geometry'), geometry='centroid', crs=PROJECTED)
county_geom = unary_union(tracts.geometry)

# Restrict observations to 2024 King County; identify physical station by site number
# and coordinates (multiple POCs at a station are not separate locations).
pm = pd.read_csv(DATA / 'pm25_daily.csv', usecols=['state_fips','county_fips','site_num','poc',
    'latitude','longitude','date_local','pm25_daily_mean','observation_count','sample_duration'])
pm['date_local'] = pd.to_datetime(pm.date_local, errors='coerce')
pm = pm[(pm.date_local.dt.year == 2024) & (pm.state_fips == 53) & (pm.county_fips == 33)].copy()
pm['pm25_daily_mean'] = pd.to_numeric(pm.pm25_daily_mean, errors='coerce')
site_keys = ['site_num', 'latitude', 'longitude']
sites = pm[site_keys].drop_duplicates().sort_values('site_num').reset_index(drop=True)
if sites.empty:
    raise RuntimeError('No 2024 PM2.5 monitoring sites found for King County (FIPS 53033).')
site_geo = gpd.GeoDataFrame(sites, geometry=gpd.points_from_xy(sites.longitude, sites.latitude), crs='EPSG:4326').to_crs(PROJECTED)
site_xy = np.column_stack([site_geo.geometry.x, site_geo.geometry.y])
cent_xy = np.column_stack([tract_pts.geometry.x, tract_pts.geometry.y])
dist = cdist(cent_xy, site_xy)  # tract centroid to closest monitor, metres
nearest_m = dist.min(axis=1)
pop = tracts.total_population_est.to_numpy()
total_pop = float(pop.sum())

records = []
def add(metric, value, unit, method, note=''):
    records.append({'metric': metric, 'value': value, 'unit': unit, 'method': method, 'interpretation_or_caveat': note})
add('king_county_tracts', len(tracts), 'tracts', 'Census tract polygons with GEOID-matched ACS population estimates', 'Tract population is an area-level estimate, not a location of individual residents.')
add('king_county_population_estimate_sum', total_pop, 'people (ACS estimate)', 'Sum of ACS total_population_est across King County tracts', 'Estimate vintage is not specified in the supplied file.')
add('monitoring_sites_2024', len(sites), 'unique site locations', 'Unique site_num and coordinate combinations in 2024 daily PM2.5 records', 'Multiple POCs at one location are counted once.')
add('site_poc_pairs_2024', len(pm[['site_num','poc','latitude','longitude']].drop_duplicates()), 'site/POC combinations', 'Unique site number, POC, and coordinates in 2024 observations')
add('daily_records_2024', len(pm), 'rows', 'Rows in pm25_daily.csv filtered to 2024 and FIPS 53/033', 'Rows are not necessarily unique calendar days or equally complete across sites.')
add('daily_site_means_2024', int(pm.groupby(site_keys).date_local.nunique().sum()), 'site-days', 'Sum of distinct observation dates by physical site', 'This counts dates with any listed record; does not imply complete daily coverage.')
valid_days = pm.dropna(subset=['pm25_daily_mean']).groupby(site_keys).date_local.nunique()
add('valid_pm25_site_days_2024', int(valid_days.sum()), 'site-days', 'Distinct dates with non-null pm25_daily_mean, summed across physical sites')
add('mean_of_daily_pm25_by_site_averages', float(pm.groupby(site_keys).pm25_daily_mean.mean().mean()), 'micrograms/m^3', 'Unweighted mean of each site’s 2024 daily means', 'Descriptive monitored values only; not a population-weighted or personal exposure estimate.')
add('tract_centroid_nearest_monitor_distance_median', float(np.median(nearest_m)/1000), 'km', 'Median straight-line distance from each King County tract centroid to nearest 2024 site', 'Centroid proximity is a geographic proxy; it does not locate residents within a tract.')
add('tract_centroid_nearest_monitor_distance_p90', float(np.percentile(nearest_m,90)/1000), 'km', '90th percentile across King County tract centroids', 'Straight-line distance, not travel distance or a pollution gradient.')
add('tract_centroid_nearest_monitor_distance_max', float(nearest_m.max()/1000), 'km', 'Maximum across King County tract centroids', 'Straight-line distance, not travel distance or a pollution gradient.')
for km in RADII_KM:
    covered = nearest_m <= km*1000
    add(f'tracts_centroid_within_{km}km', int(covered.sum()), 'tracts', f'Tract centroid within {km} km straight-line of any site')
    add(f'tracts_centroid_within_{km}km_share', float(covered.mean()*100), 'percent of tracts', f'Count share with centroid within {km} km of any site')
    pcover = float(pop[covered].sum())
    add(f'population_in_tracts_centroid_within_{km}km', pcover, 'people (ACS estimate)', f'Sum of population in tracts whose centroid is within {km} km of any site', 'Not people proven to live within the radius; tract-level population assigned to centroid for this summary.')
    add(f'population_share_tract_centroid_within_{km}km', 100*pcover/total_pop if total_pop else np.nan, 'percent of ACS population', f'Population-weighted using whole tract populations for centroids within {km} km', 'A tract may extend across the radius; this is not an areal population overlay.')

# Land cover: classify NLCD-style classes 21-24 as developed. The supplied raster has
# no embedded acquisition-year metadata in its tags, so no year is attributed here.
with rasterio.open(DATA / 'landcover_wa.tif') as src:
    tr_proj = tracts.to_crs(src.crs)
    county_raster_geom = unary_union(tr_proj.geometry)
    bounds = county_raster_geom.bounds
    win = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
    arr = src.read(1, window=win, boundless=True, fill_value=src.nodata or 0)
    trans = src.window_transform(win)
    in_county = geometry_mask([mapping(county_raster_geom)], out_shape=arr.shape, transform=trans, invert=True, all_touched=False)
    valid = in_county & (arr != src.nodata) & (arr != 0)
    developed = np.isin(arr, list(DEVELOPED_NLCD))
    cell_area = abs(src.res[0] * src.res[1])
    land_n = int(valid.sum()); dev_n = int((valid & developed).sum())
    add('county_landcover_valid_area', land_n*cell_area/1e6, 'km^2', 'Valid nonzero raster cell centers inside union of King County tract polygons', '30 m raster cells; county geometry and raster cell-center inclusion determine boundary.')
    add('county_developed_land_area', dev_n*cell_area/1e6, 'km^2', 'Raster classes 21-24 within county tract union', 'Developed includes NLCD developed open space (21); raster year not available in supplied tags.')
    add('county_developed_land_share', 100*dev_n/land_n if land_n else np.nan, 'percent of valid raster area', 'Developed area divided by valid nonzero land-cover area in county')
    for km in RADII_KM:
        # Union buffered sites so overlapping buffers are not double counted.
        buffers = unary_union([p.buffer(km*1000) for p in site_geo.geometry])
        buf_geom = gpd.GeoSeries([buffers], crs=PROJECTED).to_crs(src.crs).iloc[0]
        in_buf = geometry_mask([mapping(buf_geom)], out_shape=arr.shape, transform=trans, invert=True, all_touched=False)
        selected = in_county & in_buf & (arr != src.nodata) & (arr != 0)
        devbuf = selected & developed
        selected_n = int(selected.sum()); devbuf_n = int(devbuf.sum())
        add(f'developed_land_within_{km}km_site_buffers', devbuf_n*cell_area/1e6, 'km^2', f'Developed raster cell area inside union of {km} km site buffers, clipped to King County', 'Geographic overlap only; no inference that all nearby residents are exposed to site readings.')
        add(f'developed_land_share_within_{km}km_site_buffers', 100*devbuf_n/selected_n if selected_n else np.nan, 'percent of valid raster area', f'Developed area / valid land-cover area inside union buffers of {km} km')
        add(f'county_developed_land_within_{km}km_buffers_share', 100*devbuf_n/dev_n if dev_n else np.nan, 'percent of county developed area', f'County developed raster area falling inside union buffers of {km} km around sites')

results = pd.DataFrame(records)
results.to_csv(OUT / 'results.csv', index=False, float_format='%.6f')
# Compact decision note generated from computed quantities
p5 = results.loc[results.metric == 'population_share_tract_centroid_within_5km','value'].iloc[0]
med = results.loc[results.metric == 'tract_centroid_nearest_monitor_distance_median','value'].iloc[0]
p90 = results.loc[results.metric == 'tract_centroid_nearest_monitor_distance_p90','value'].iloc[0]
maxd = results.loc[results.metric == 'tract_centroid_nearest_monitor_distance_max','value'].iloc[0]
county_dev = results.loc[results.metric == 'county_developed_land_share','value'].iloc[0]
dev5 = results.loc[results.metric == 'county_developed_land_within_5km_buffers_share','value'].iloc[0]
site_count = len(sites)
mean_pm = results.loc[results.metric == 'mean_of_daily_pm25_by_site_averages','value'].iloc[0]
note = f'''# Decision note: do 2024 PM2.5 monitors describe King County residents?\n\n**Verdict: not adequately demonstrated by these data.** Four unique 2024 monitoring locations are present, with a countywide geographic pattern that is highly concentrated in Seattle rather than distributed across King County. The tract-centroid distance to the nearest monitor is {med:.1f} km at the median, {p90:.1f} km at the 90th percentile, and {maxd:.1f} km at the maximum. Only {p5:.1f}% of the ACS-estimated population lives in tracts whose centroid is within 5 km of a monitor. This is a tract-centroid screening measure—not a count of people within 5 km—and should not be read as literal population coverage.\n\nThe land-cover overlay provides a separate geographic signal: NLCD-style developed classes 21–24 account for {county_dev:.1f}% of valid raster area in King County, and {dev5:.1f}% of that developed area falls within the union of 5-km monitor buffers. Buffer overlap indicates where sites are near developed land; it does not show that monitors sample all developed neighborhoods or capture their pollution gradients.\n\nThe supplied daily file includes 2024 observations and an unweighted mean of site-level daily means of {mean_pm:.2f} µg/m³ (descriptive only). Monitor readings establish conditions at those instruments on recorded days. The supplied inputs do **not** establish personal or residential exposure, population-weighted ambient concentrations, within-tract spatial variation, indoor exposure, time-activity, or whether these locations represent countywide temporal/spatial patterns. No spatial prediction or exposure model is included. Therefore the strong claim that monitoring-site readings adequately describe conditions experienced by King County residents is unsupported; the evidence supports only a limited account of readings at a few sites and their geographic proximity to tracts/developed land.\n\n**Methods and caveats.** Physical sites are unique site number/coordinates; separate parameter-occurrence codes at one coordinate count as one location. Population is summed from the supplied ACS tract estimates, with each tract treated as a centroid for distance summaries. Developed land is classified as raster classes 21–24; the raster tags do not identify its year. Straight-line distances and 30-m cell overlays are geographic summaries, not exposure estimates.\n'''
(OUT / 'decision_note.md').write_text(note)
print('wrote', OUT/'results.csv', 'rows',len(results),'and',OUT/'decision_note.md')
print(results[results.metric.str.contains('monitoring_sites|distance_|within_5km|developed_land_share|county_developed_land_within_5km|population_share_tract_centroid_within_5km')][['metric','value','unit']].to_string(index=False))
'''
open(os.path.join(W,'analysis.py'),'w').write(script)
print('saved',len(script))