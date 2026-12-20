#!/usr/bin/env python3
"""Validate and map 2024 Pennsylvania PM2.5 monitoring-site summaries.

Inputs (read only): pm25_daily.csv and counties.geojson in AGENT_DATA_DIR.
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE.
"""
from pathlib import Path
import os, json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection
from shapely.geometry import shape, Point
from shapely.ops import unary_union

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
CSV = DATA / 'pm25_daily.csv'
GEO = DATA / 'counties.geojson'

# Load only the source table and preserve the supplied daily observations.
df = pd.read_csv(CSV, parse_dates=['date_local'])
all_rows = len(df)
pa = df.loc[(df.state_fips == 42) & (df.date_local.dt.year == 2024)].copy()
assert len(pa) > 0
assert pa.date_local.min() == pd.Timestamp('2024-01-01')
assert pa.date_local.max() == pd.Timestamp('2024-12-31')
assert pa.units.nunique() == 1 and pa.units.iloc[0] == 'Micrograms/cubic meter (LC)'
assert pa.pm25_daily_mean.notna().all()
assert pa[['latitude','longitude','county_fips','site_num','poc']].notna().all().all()

# A physical monitoring location is the AQS-style state/county/site tuple,
# not each POC or row. Validate its coordinates are stable.
sitekey = ['state_fips','county_fips','site_num']
coord_counts = pa.groupby(sitekey)[['latitude','longitude']].nunique()
assert (coord_counts == 1).all().all(), 'Coordinates change within a site identifier.'
coords = pa.groupby(sitekey, as_index=False).agg(
    latitude=('latitude','first'), longitude=('longitude','first'),
    raw_rows=('date_local','size'), pocs=('poc','nunique'))

# Input GeoJSON declares CRS84, i.e. longitude/latitude. Select all 67 PA
# counties; check that each monitoring coordinate falls in its coded county.
with GEO.open() as f:
    gj = json.load(f)
pa_features = [ft for ft in gj['features'] if str(ft['properties']['STATEFP']).zfill(2) == '42']
assert len(pa_features) == 67
county_by_geoid = {str(ft['properties']['GEOID']).zfill(5): ft for ft in pa_features}
assert len(county_by_geoid) == 67
polygons = {geoid: shape(ft['geometry']) for geoid, ft in county_by_geoid.items()}
for r in coords.itertuples(index=False):
    fips = f'{int(r.state_fips):02d}{int(r.county_fips):03d}'
    pt = Point(float(r.longitude), float(r.latitude))
    assert fips in polygons, f'Missing county boundary {fips}'
    containing = [g for g, poly in polygons.items() if poly.covers(pt)]
    assert containing == [fips], f'County assignment mismatch/ambiguous: {fips} vs {containing}'

# Rows can repeat for the same location/POC/date under different sample
# durations. First average those duration-level versions within POC/date,
# then average POCs equally within each location/date. Finally average the
# valid location-days equally for the 2024 site summary.
pocday = pa.groupby(sitekey + ['poc','date_local'], as_index=False).agg(
    pm25_poc_day=('pm25_daily_mean','mean'))
siteday = pocday.groupby(sitekey + ['date_local'], as_index=False).agg(
    pm25_site_day=('pm25_poc_day','mean'), pocs_reporting=('poc','nunique'))
summary = siteday.groupby(sitekey, as_index=False).agg(
    pm25_2024_mean=('pm25_site_day','mean'), valid_days=('date_local','nunique'),
    site_day_min=('pm25_site_day','min'), site_day_max=('pm25_site_day','max'),
    pocs_reporting_days=('pocs_reporting','sum'))
summary = summary.merge(coords, on=sitekey, validate='one_to_one')
summary['site_id'] = summary.apply(lambda r: f"42-{int(r.county_fips):03d}-{int(r.site_num):04d}", axis=1)
summary['county_fips5'] = summary.apply(lambda r: f"42{int(r.county_fips):03d}", axis=1)
summary['county_name'] = summary.county_fips5.map(lambda g: county_by_geoid[g]['properties']['NAME'])
summary['coverage_fraction'] = summary.valid_days / 366.0
summary['units'] = pa.units.iloc[0]
summary = summary.sort_values('site_id').reset_index(drop=True)
assert len(summary) == coords.shape[0]
assert summary.site_id.is_unique
assert summary.valid_days.between(1,366).all()
assert summary.pm25_2024_mean.between(0, 50).all()

# Write one row per physical site: never one marker per sample date/POC.
cols = ['site_id','state_fips','county_fips5','county_name','site_num',
        'latitude','longitude','pm25_2024_mean','units','valid_days',
        'coverage_fraction','pocs_reporting_days','pocs','raw_rows','site_day_min','site_day_max']
summary[cols].to_csv(OUT/'map_data.csv', index=False, float_format='%.5f')

# Map PA county support and exact point coordinates (no jitter/interpolation).
fig, ax = plt.subplots(figsize=(10.6, 8.0), constrained_layout=True)
patches=[]
site_counties=set(summary.county_fips5)
facecolors=[]
for geoid, geom in polygons.items():
    geoms = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]
    for poly in geoms:
        patches.append(MplPolygon(np.asarray(poly.exterior.coords), closed=True))
        facecolors.append('#e7edf2' if geoid in site_counties else '#fbfbfb')
pc = PatchCollection(patches, facecolor=facecolors, edgecolor='#aeb8c2',
                     linewidth=0.55, zorder=1)
ax.add_collection(pc)
# Pennsylvania outline for visual frame
outline = unary_union(list(polygons.values()))
geoms = list(outline.geoms) if outline.geom_type == 'MultiPolygon' else [outline]
for poly in geoms:
    xy=np.asarray(poly.exterior.coords)
    ax.plot(xy[:,0],xy[:,1],color='#59636e',linewidth=1.25,zorder=2)
sc=ax.scatter(summary.longitude, summary.latitude, c=summary.pm25_2024_mean,
              cmap='viridis', vmin=4.5, vmax=10.5, s=8, marker='o',
              edgecolors='white', linewidths=0.45, alpha=0.95, zorder=4)
cb=fig.colorbar(sc, ax=ax, shrink=0.79, pad=0.025)
cb.set_label('2024 site mean of daily PM$_{2.5}$ values (µg/m³)', fontsize=10)
cb.set_ticks([5,6,7,8,9,10])
ax.set_xlim(-80.65,-74.65); ax.set_ylim(39.55,42.65)
ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Longitude (°; CRS84)', fontsize=10)
ax.set_ylabel('Latitude (°; CRS84)', fontsize=10)
ax.set_title('Pennsylvania PM$_{2.5}$ monitoring sites | 2024', fontsize=15, weight='bold', pad=11)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(facecolor='#e7edf2', edgecolor='#aeb8c2', label='County with ≥1 site'),
                   Patch(facecolor='#fbfbfb', edgecolor='#aeb8c2', label='No supplied site')],
          loc='upper left', frameon=True, framealpha=.95, fontsize=8)
fig.text(0.13, 0.025,
         f"{len(summary)} sites · {summary.county_name.nunique()} counties with sites · {len(pa):,} source rows. "
         'No-site counties indicate missing monitoring support in these inputs, not zero/low PM₂.₅.',
         fontsize=8.5, color='#303943', ha='left', va='bottom')
ax.grid(color='#dce1e5', linewidth=.35, alpha=.6, zorder=0)
for spine in ax.spines.values(): spine.set_color('#84909b')
fig.savefig(OUT/'map.png', dpi=220, facecolor='white')
plt.close(fig)

# Summary of validation metrics retained in the run log.
print(json.dumps({
  'input_rows_all': all_rows, 'pa_2024_source_rows': len(pa),
  'pa_sites': len(summary), 'counties_with_sites': int(summary.county_name.nunique()),
  'pa_counties_in_boundary': len(pa_features), 'county_assignment_mismatches': 0,
  'unambiguous_point_in_county': len(coords),
  'source_durations': pa.sample_duration.value_counts().to_dict(),
  'poc_date_groups': len(pocday), 'site_dates': len(siteday),
  'duplicate_source_rows_removed_by_poc_day_averaging': len(pa)-len(pocday),
  'value_range_site_mean': [round(float(summary.pm25_2024_mean.min()),3),round(float(summary.pm25_2024_mean.max()),3)],
  'outputs': [str(OUT/'map.png'),str(OUT/'map_data.csv')]
}, indent=2))
