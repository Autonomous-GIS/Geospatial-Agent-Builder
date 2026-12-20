#!/usr/bin/env python3
"""Assess Washington county road-length maps and export reproducible artifacts.

Inputs are read-only. By default, inputs are ../input and outputs are this
script's directory; AGENT_DATA_DIR/AGENT_WORKSPACE override these paths.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
DATA = Path(os.environ.get('AGENT_DATA_DIR', HERE.parent / 'input'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', HERE))
OUT.mkdir(parents=True, exist_ok=True)
CRS_METRIC = 'EPSG:5070'  # NAD83 / Conus Albers; suitable area/length units for WA

# County boundaries and stable 5-character GEOIDs.
counties = gpd.read_file(DATA / 'counties.geojson')
counties = counties.loc[counties['STATEFP'].astype(str).str.zfill(2) == '53'].copy()
counties['GEOID'] = counties['GEOID'].astype(str).str.zfill(5)
if len(counties) != 39 or counties['GEOID'].nunique() != 39:
    raise ValueError(f'Expected 39 unique Washington counties, got {len(counties)}')

# Measure every supplied road feature only after projecting out of geographic CRS.
roads = gpd.read_file(DATA / 'roads_wa.gpkg', layer='roads')
if not roads.crs:
    raise ValueError('Road layer has no CRS')
if roads['county_geoid'].isna().any():
    raise ValueError('Road features with missing county_geoid require review')
roads['county_geoid'] = roads['county_geoid'].astype(str).str.zfill(5)
if set(roads['state_code'].dropna().unique()) != {'WA'}:
    raise ValueError('Expected WA-only road features')
if not set(roads['county_geoid'].unique()).issubset(set(counties['GEOID'])):
    raise ValueError('Road county GEOIDs do not all match WA county boundaries')
if roads.geometry.is_empty.any() or (~roads.geometry.is_valid).any():
    raise ValueError('Empty or invalid road geometries require review')
roads['feature_km'] = roads.to_crs(CRS_METRIC).geometry.length / 1000.0
# Exact duplicate geometries within a county are counted once for a unique
# centerline-network sensitivity measure. Different county assignments remain.
roads['_wkb'] = roads.geometry.normalize().to_wkb()
unique_rows = roads.drop_duplicates(['county_geoid', '_wkb'])
raw = roads.groupby('county_geoid').agg(
    raw_mapped_feature_km=('feature_km', 'sum'),
    road_feature_count=('feature_km', 'size'),
)
unique = unique_rows.groupby('county_geoid').agg(
    exact_geometry_unique_km=('feature_km', 'sum'),
    unique_geometry_count=('feature_km', 'size'),
)

population = pd.read_csv(DATA / 'county_population.csv', dtype={'GEOID': str})
population['GEOID'] = population['GEOID'].str.zfill(5)
if population['GEOID'].duplicated().any():
    raise ValueError('Population table has duplicate GEOIDs')

# CENSUSAREA is supplied as land area in square miles; convert to square km.
gdf = counties.to_crs(CRS_METRIC).merge(raw, left_on='GEOID', right_index=True, how='left')
gdf = gdf.merge(unique, left_on='GEOID', right_index=True, how='left')
gdf = gdf.merge(population[['GEOID', 'population_2024']], on='GEOID', how='left')
if gdf[['raw_mapped_feature_km', 'exact_geometry_unique_km', 'population_2024']].isna().any().any():
    raise ValueError('Missing road or population values after county join')
if (gdf['population_2024'] <= 0).any() or (gdf['CENSUSAREA'] <= 0).any():
    raise ValueError('Nonpositive population or land area')
gdf['census_land_area_km2'] = gdf['CENSUSAREA'] * 2.58999
gdf['duplicate_feature_excess_km'] = gdf['raw_mapped_feature_km'] - gdf['exact_geometry_unique_km']
gdf['duplicate_excess_pct'] = 100 * gdf['duplicate_feature_excess_km'] / gdf['raw_mapped_feature_km']
gdf['feature_km_per_1000_population'] = gdf['raw_mapped_feature_km'] / gdf['population_2024'] * 1000
gdf['unique_km_per_1000_population'] = gdf['exact_geometry_unique_km'] / gdf['population_2024'] * 1000
gdf['unique_km_per_100_land_km2'] = gdf['exact_geometry_unique_km'] / gdf['census_land_area_km2'] * 100
# Rank 1 is the smallest value; ranks are descriptive within these 39 counties.
for val, col in [
    ('raw_mapped_feature_km', 'raw_total_rank_low_to_high'),
    ('exact_geometry_unique_km', 'unique_total_rank_low_to_high'),
    ('feature_km_per_1000_population', 'feature_per_capita_rank_low_to_high'),
    ('unique_km_per_1000_population', 'unique_per_capita_rank_low_to_high'),
    ('unique_km_per_100_land_km2', 'unique_density_rank_low_to_high'),
]:
    gdf[col] = gdf[val].rank(method='min').astype(int)
gdf['per_capita_vs_raw_total_rank_change'] = gdf['unique_per_capita_rank_low_to_high'] - gdf['raw_total_rank_low_to_high']

# CSV: retains original feature sum, overlap-sensitive unique line estimate,
# both per-capita variants, area diagnostic and ranks for auditing.
cols = [
    'GEOID', 'NAME', 'population_2024', 'CENSUSAREA', 'census_land_area_km2',
    'road_feature_count', 'unique_geometry_count', 'raw_mapped_feature_km',
    'exact_geometry_unique_km', 'duplicate_feature_excess_km', 'duplicate_excess_pct',
    'feature_km_per_1000_population', 'unique_km_per_1000_population',
    'unique_km_per_100_land_km2', 'raw_total_rank_low_to_high',
    'unique_total_rank_low_to_high', 'feature_per_capita_rank_low_to_high',
    'unique_per_capita_rank_low_to_high', 'unique_density_rank_low_to_high',
    'per_capita_vs_raw_total_rank_change'
]
tab = gdf[cols].sort_values('NAME').copy()
tab.to_csv(OUT / 'map_data.csv', index=False, float_format='%.4f')

# Original: direct map of the supplied feature-sum measure, with its own unit legend.
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.titlesize': 12, 'figure.titlesize': 17})
fig, ax = plt.subplots(figsize=(9, 10), constrained_layout=True)
gdf.plot(column='raw_mapped_feature_km', ax=ax, cmap='YlOrRd', edgecolor='#545454', linewidth=0.45,
         legend=True, legend_kwds={'label': 'Mapped road-feature length (km)', 'shrink': 0.68, 'format': '%.0f'})
ax.set_title('Washington counties | Total mapped road length', loc='left', fontweight='bold', pad=12)
ax.text(0, 1.005, 'Unnormalized feature-length sum; larger counties/populations tend to accumulate more km.',
        transform=ax.transAxes, fontsize=9, color='#444444', va='bottom')
ax.set_axis_off()
fig.savefig(OUT / 'original_map.png', dpi=220, bbox_inches='tight', facecolor='white')
plt.close(fig)

# Revised representation: pair original stock ranking and unique centerline km/resident
# ranking. Shared ordinal rank legend is comparable across unlike units.
bounds = [0.5, 8.5, 16.5, 24.5, 32.5, 39.5]
colors = ['#f1eef6', '#bdc9e1', '#74a9cf', '#2b8cbe', '#045a8d']
cmap = ListedColormap(colors)
norm = BoundaryNorm(bounds, cmap.N)
rank_labels = ['Lowest (1–8)', '9–16', '17–24', '25–32', 'Highest (33–39)']
fig, axes = plt.subplots(1, 2, figsize=(16, 10), constrained_layout=False)
rank_fields = ['raw_total_rank_low_to_high', 'unique_per_capita_rank_low_to_high']
titles = [
    'A. Total mapped road-feature length',
    'B. Unique mapped line km per 1,000 residents (2024)',
]
for ax, field, title in zip(axes, rank_fields, titles):
    gdf.plot(column=field, ax=ax, cmap=cmap, norm=norm, edgecolor='#555555', linewidth=0.42)
    ax.set_title(title, loc='left', fontweight='bold', fontsize=12, pad=10)
    ax.set_axis_off()
    # Direct county labels; small type preserves legibility statewide.
    points = gdf.geometry.representative_point()
    # Southern county labels need small offsets to prevent Columbia/Garfield overlap.
    label_offsets = {'Columbia': (-7, 7), 'Garfield': (8, 7), 'Asotin': (5, -5)}
    for (_, row), pt in zip(gdf.iterrows(), points):
        ax.annotate(row['NAME'], (pt.x, pt.y), xytext=label_offsets.get(row['NAME'], (0, 0)),
                    textcoords='offset points', ha='center', va='center', fontsize=5.6,
                    color='#202020', annotation_clip=True,
                    bbox={'boxstyle':'round,pad=0.10', 'fc':'white', 'ec':'none', 'alpha':0.65})
fig.suptitle('Washington road stock looks different after population normalization',
             x=0.5, y=0.97, fontweight='bold')
fig.text(0.5, 0.925,
         'Common legend shows within-Washington rank (1 = lowest); right panel removes exact duplicate line geometries within county.',
         ha='center', fontsize=9, color='#444444')
handles = [Patch(facecolor=colors[i], edgecolor='#777777', label=rank_labels[i]) for i in range(5)]
fig.legend(handles=handles, loc='lower center', ncol=5, title='County rank (same ordinal classes in both panels)',
           frameon=False, bbox_to_anchor=(0.5, 0.035), fontsize=9, title_fontsize=9)
fig.text(0.5, 0.012,
         'Per-capita road length is a relative stock-to-resident proxy—not a measure of access, road condition, capacity, or service quality.',
         ha='center', fontsize=8, color='#444444')
fig.subplots_adjust(left=0.03, right=0.97, top=0.90, bottom=0.13, wspace=0.03)
fig.savefig(OUT / 'revised_map.png', dpi=220, bbox_inches='tight', facecolor='white')
plt.close(fig)

print(f'Counties: {len(gdf)}; raw mapped feature length: {gdf.raw_mapped_feature_km.sum():.1f} km')
print(f'Exact-geometry unique length: {gdf.exact_geometry_unique_km.sum():.1f} km; removed {gdf.duplicate_feature_excess_km.sum():.1f} km ({100*gdf.duplicate_feature_excess_km.sum()/gdf.raw_mapped_feature_km.sum():.2f}%)')
print('Lowest unique km/1,000 residents:', ', '.join(gdf.nsmallest(8, 'unique_km_per_1000_population')['NAME'].tolist()))
for name in ['King', 'Clark', 'Pierce', 'Snohomish', 'Spokane', 'Garfield', 'Columbia']:
    row = gdf.loc[gdf.NAME == name].iloc[0]
    print(f"{name}: raw total rank {row.raw_total_rank_low_to_high}, unique km/1k rank {row.unique_per_capita_rank_low_to_high}, {row.unique_km_per_1000_population:.2f} km/1k")
