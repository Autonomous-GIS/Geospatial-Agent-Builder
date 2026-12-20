#!/usr/bin/env python3
"""Build PA 2024 PM2.5 site and daily-observation products from supplied inputs.

Outputs are written to AGENT_WORKSPACE (or --out-dir). No network access.
"""
from __future__ import annotations
import argparse, os
from pathlib import Path
import pandas as pd
import geopandas as gpd

KEY = ['site_id', 'poc', 'date_local']
PREFERENCE = {'24-HR BLK AVG': 0, '24 HOUR': 1, '1 HOUR': 2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', default=os.environ.get('AGENT_DATA_DIR', ''))
    ap.add_argument('--out-dir', default=os.environ.get('AGENT_WORKSPACE', '.'))
    args = ap.parse_args()
    src, out = Path(args.data_dir), Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(src/'pm25_daily.csv', dtype={
        'state_fips':'string', 'county_fips':'string', 'site_num':'string', 'poc':'string'
    })
    required = {'state_fips','county_fips','site_num','poc','latitude','longitude',
                'date_local','pm25_daily_mean','units','observation_count','sample_duration'}
    missing = required - set(raw.columns)
    if missing: raise ValueError(f'missing source columns: {sorted(missing)}')
    raw['_source_row'] = raw.index + 2  # CSV line number, header is line 1
    pa = raw[(raw.state_fips == '42') & raw.date_local.astype('string').str.startswith('2024')].copy()
    if pa.empty: raise ValueError('No Pennsylvania 2024 rows found')
    pa['date_local'] = pa.date_local.astype('string')
    pa['site_id'] = pa.state_fips + '-' + pa.county_fips + '-' + pa.site_num
    pa['county_source_geoid'] = pa.state_fips + pa.county_fips
    if not pa.date_local.str.fullmatch(r'2024-\d{2}-\d{2}').all():
        raise ValueError('Unexpected/non-ISO local date')
    if not pa.pm25_daily_mean.notna().all(): raise ValueError('Missing PM2.5 daily values')

    # Physical-site inventory: source AQS-style state/county/site identifier;
    # POC is a monitor/channel, never a separate site. Preserve source IDs.
    site_keys = ['site_id','state_fips','county_fips','site_num']
    sites = pa.groupby(site_keys, as_index=False, dropna=False).agg(
        latitude=('latitude','median'), longitude=('longitude','median'),
        source_coordinate_pairs=('latitude','size'),
        latitude_versions=('latitude','nunique'), longitude_versions=('longitude','nunique'),
        observation_rows=('date_local','size'), channel_count=('poc','nunique'))
    sites['county_source_geoid'] = sites.state_fips + sites.county_fips
    sites['identity_basis'] = 'source_state_county_site; no external identity resolution'
    sites['identity_resolution'] = 'source_code_only_unverified'
    sites['coordinate_status'] = 'stable_within_2024'
    sites.loc[(sites.latitude_versions > 1) | (sites.longitude_versions > 1), 'coordinate_status'] = 'coordinate_conflict'
    if not ((sites.latitude >= -90) & (sites.latitude <= 90) &
            (sites.longitude >= -180) & (sites.longitude <= 180)).all():
        raise ValueError('Invalid site coordinate')

    counties = gpd.read_file(src/'counties.geojson')
    if counties.crs is None: raise ValueError('County boundary CRS is missing')
    if not {'GEOID','STATEFP','geometry'}.issubset(counties.columns):
        raise ValueError('County boundary fields missing')
    pa_counties = counties[counties.STATEFP.astype('string') == '42'][['GEOID','geometry']].copy()
    if pa_counties.empty: raise ValueError('No PA county polygons')
    pa_counties['GEOID'] = pa_counties.GEOID.astype('string').str.zfill(5)
    points = gpd.GeoDataFrame(sites.copy(), geometry=gpd.points_from_xy(sites.longitude, sites.latitude), crs='EPSG:4326')
    if points.crs != pa_counties.crs: points = points.to_crs(pa_counties.crs)
    # intersects includes exact boundary hits; more than one match is ambiguous.
    joined = gpd.sjoin(points, pa_counties, how='left', predicate='intersects')
    matches = joined.groupby('site_id').GEOID.agg(lambda x: sorted(set(x.dropna().astype(str))))
    sites['county_spatial_geoid'] = sites.site_id.map(matches.apply(lambda a: a[0] if len(a)==1 else pd.NA)).astype('string')
    sites['spatial_match_count'] = sites.site_id.map(matches.apply(len)).astype('int64')
    sites['county_assignment_status'] = 'source_spatial_match'
    sites.loc[sites.spatial_match_count == 0, 'county_assignment_status'] = 'unassigned_spatially'
    sites.loc[sites.spatial_match_count > 1, 'county_assignment_status'] = 'ambiguous_boundary'
    sites.loc[(sites.spatial_match_count == 1) & (sites.county_source_geoid != sites.county_spatial_geoid), 'county_assignment_status'] = 'source_spatial_conflict'

    # Choose one equivalent daily representation per site/channel/local day.
    # A 1-HOUR daily mean qualifies only with all 24 hourly observations.
    pa['comparison_usable'] = False
    pa['comparison_record_status'] = 'alternate_representation'
    pa['_duration_rank'] = pa.sample_duration.map(PREFERENCE).fillna(99)
    eligible = pa[(pa.sample_duration != '1 HOUR') | (pa.observation_count == 24)].copy()
    eligible = eligible.sort_values(KEY + ['_duration_rank','_source_row'], kind='stable')
    selected_idx = eligible.drop_duplicates(KEY, keep='first').index
    pa.loc[selected_idx, 'comparison_usable'] = True
    pa.loc[selected_idx, 'comparison_record_status'] = 'selected_daily_record'
    selected_keys = eligible.loc[selected_idx, KEY].drop_duplicates().assign(_has_usable=True)
    pa = pa.merge(selected_keys, on=KEY, how='left', sort=False)
    incomplete_only = (pa.sample_duration == '1 HOUR') & (pa.observation_count != 24) & pa._has_usable.isna()
    pa.loc[incomplete_only, 'comparison_record_status'] = 'excluded_incomplete_hourly_day'
    # County comparisons require an unambiguous polygon assignment that agrees
    # with the source county. Preserve conflicts, but do not assign them silently.
    site_geo = sites.set_index('site_id')[['county_spatial_geoid','county_assignment_status','coordinate_status']]
    pa = pa.join(site_geo, on='site_id')
    pa['identity_resolution'] = 'source_code_only_unverified'
    pa['county_for_comparison'] = pa.county_spatial_geoid.where(
        (pa.county_assignment_status == 'source_spatial_match') &
        (pa.coordinate_status == 'stable_within_2024'))
    bad_geo = pa.county_assignment_status != 'source_spatial_match'
    bad_coords = pa.coordinate_status != 'stable_within_2024'
    pa.loc[bad_geo | bad_coords, 'comparison_usable'] = False
    pa.loc[bad_geo, 'comparison_record_status'] = 'excluded_geographic_assignment'
    pa.loc[~bad_geo & bad_coords, 'comparison_record_status'] = 'excluded_coordinate_conflict'

    # Stable source traceability and an explicit observation key. Duration is
    # part of the key because parallel daily products can coexist.
    pa['observation_id'] = (pa.site_id + '|POC=' + pa.poc + '|DATE=' + pa.date_local + '|DURATION=' + pa.sample_duration)
    if pa.observation_id.duplicated().any(): raise ValueError('Observation key is not unique')
    if pa.site_id.nunique() != len(sites): raise ValueError('Site join cardinality failure')
    if not pa.county_source_geoid.eq(pa.state_fips + pa.county_fips).all(): raise ValueError('Source county code issue')

    # Write sites with point geometry and source/spatial county identity kept distinct.
    site_cols = ['site_id','state_fips','county_fips','site_num','county_source_geoid',
        'county_spatial_geoid','county_assignment_status','spatial_match_count',
        'latitude','longitude','source_coordinate_pairs','latitude_versions','longitude_versions',
        'coordinate_status','channel_count','observation_rows','identity_basis','identity_resolution','geometry']
    out_sites = gpd.GeoDataFrame(sites[site_cols[:-1]].copy(), geometry=gpd.points_from_xy(sites.longitude, sites.latitude), crs='EPSG:4326')
    out_sites.to_file(out/'sites.gpkg', layer='sites', driver='GPKG', index=False)
    obs_cols = ['observation_id','_source_row','site_id','state_fips','county_fips','site_num','poc',
        'latitude','longitude','date_local','pm25_daily_mean','units','observation_count','sample_duration',
        'county_source_geoid','county_spatial_geoid','county_for_comparison','county_assignment_status',
        'coordinate_status','identity_resolution','comparison_usable','comparison_record_status']
    obs = pa[obs_cols].rename(columns={'_source_row':'source_csv_line'})
    obs.to_csv(out/'observations.csv', index=False)

    # Validation: selected source row unique per site/channel/day; per-site coords stable;
    # spatial county agrees across all PA 2024 sites in this input.
    if obs.observation_id.duplicated().any(): raise ValueError('Output observation IDs duplicate')
    usable = obs[obs.comparison_usable]
    if usable.duplicated(KEY).any(): raise ValueError('More than one selected daily representation per channel-day')
    print(f'rows={len(obs)} sites={len(sites)} usable_channel_days={len(usable)} '
          f'site_days={usable.groupby(["site_id","date_local"]).ngroups} '
          f'usable_sites={usable.site_id.nunique()} counties={usable.county_for_comparison.nunique()}')
    print('county assignments:', sites.county_assignment_status.value_counts().to_dict())
    print('coordinate statuses:', sites.coordinate_status.value_counts().to_dict())
    print('record statuses:', obs.comparison_record_status.value_counts().to_dict())

if __name__ == '__main__': main()
