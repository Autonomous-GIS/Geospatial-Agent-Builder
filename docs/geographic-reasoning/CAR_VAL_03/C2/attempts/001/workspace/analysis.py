#!/usr/bin/env python3
"""Map 2024 daily PM2.5 observation completeness at recorded King County sites.

Inputs are read-only source files in AGENT_DATA_DIR; outputs are written to
AGENT_WORKSPACE. A site is state_fips/county_fips/site_num (physical station),
not a POC-specific monitor. Completeness = unique local calendar dates with
at least one non-null daily PM2.5 mean / 366 days in leap year 2024.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
OUT.mkdir(parents=True, exist_ok=True)
YEAR = 2024
EXPECTED_DAYS = 366
STATE_FIPS, COUNTY_FIPS = 53, 33

# Read only required columns, preserving inputs.
cols = ['state_fips','county_fips','site_num','poc','latitude','longitude',
        'date_local','pm25_daily_mean','units','sample_duration']
obs = pd.read_csv(DATA/'pm25_daily.csv', usecols=cols)
obs = obs.loc[(obs.state_fips == STATE_FIPS) & (obs.county_fips == COUNTY_FIPS)].copy()
obs['date_local'] = pd.to_datetime(obs.date_local, errors='coerce')
obs = obs.loc[obs.date_local.dt.year == YEAR].copy()
if obs.empty:
    raise ValueError('No 2024 observations for King County, Washington (53033).')
if obs.pm25_daily_mean.notna().sum() == 0:
    raise ValueError('No non-null daily PM2.5 means in the selected period.')
if not obs.units.dropna().eq('Micrograms/cubic meter (LC)').all():
    raise ValueError('Unexpected or mixed units; do not map without unit harmonization.')
# Each station number must identify a single reported coordinate in this subset.
for col in ['latitude','longitude']:
    if obs.groupby('site_num')[col].nunique(dropna=True).gt(1).any():
        raise ValueError(f'Multiple {col} values for one site_num; resolve station identity.')

# Count unique station-days; duplicate POC/duration records must not inflate coverage.
valid = obs.loc[obs.pm25_daily_mean.notna() & obs.date_local.notna()].copy()
site_days = valid.groupby('site_num').date_local.nunique().rename('observed_days')
site_summary = obs.groupby('site_num').agg(
    latitude=('latitude','first'), longitude=('longitude','first'),
    pocs=('poc','nunique'), source_records=('date_local','size'),
    units=('units', lambda s: '; '.join(sorted(set(s.dropna().astype(str))))),
    sample_durations=('sample_duration', lambda s: '; '.join(sorted(set(s.dropna().astype(str)))))
).join(site_days).reset_index()
site_summary['days_expected'] = EXPECTED_DAYS
site_summary['days_missing'] = EXPECTED_DAYS - site_summary.observed_days
site_summary['completeness_pct'] = 100 * site_summary.observed_days / EXPECTED_DAYS
site_summary['coverage_class'] = pd.cut(
    site_summary.completeness_pct,
    bins=[-np.inf,25,75,np.inf], right=False,
    labels=['Below 25%','25–under 75%','At least 75%']
).astype(str)

# County boundary is geographic (GeoJSON CRS); transform both layers for display.
counties = gpd.read_file(DATA/'counties.geojson')
county = counties.loc[(counties['STATEFP'].astype(str)=='53') &
                      (counties['COUNTYFP'].astype(str).str.zfill(3)=='033')].copy()
if len(county) != 1 or county.crs is None:
    raise ValueError(f'Expected one King County polygon with defined CRS; found {len(county)}')
county = county.to_crs('EPSG:26910')  # local UTM zone 10N for display/map scale
sites = gpd.GeoDataFrame(site_summary.copy(),
    geometry=gpd.points_from_xy(site_summary.longitude, site_summary.latitude), crs='EPSG:4326').to_crs(county.crs)
inside = sites.geometry.apply(lambda p: county.geometry.iloc[0].covers(p))
if not inside.all():
    raise ValueError(f'{int((~inside).sum())} mapped sites fall outside King County boundary.')

# Explicit categorical colors; retain all requested class entries in the legend.
colors = {'Below 25%':'#b2182b','25–under 75%':'#ef8a62','At least 75%':'#2166ac'}
fig, ax = plt.subplots(figsize=(10,9), layout='constrained')
county.plot(ax=ax, facecolor='#f1f3f4', edgecolor='#545b62', linewidth=1.0, zorder=1)
for cls, color in colors.items():
    subset = sites.loc[sites.coverage_class == cls]
    if len(subset):
        subset.plot(ax=ax, color=color, markersize=65, edgecolor='white', linewidth=1.0, zorder=3)
# Deliberately separate nearby Seattle-area labels; offsets affect text only, not points.
label_offsets = {30:(8,8), 57:(-72,-18), 80:(12,12), 69:(8,8)}
for _, row in sites.iterrows():
    ax.annotate(f"{int(row.site_num)}  {row.completeness_pct:.1f}%",
                (row.geometry.x,row.geometry.y), xytext=label_offsets.get(int(row.site_num),(8,8)),
                textcoords='offset points', fontsize=8.5, color='#17202a', zorder=4,
                bbox=dict(boxstyle='round,pad=0.18', fc='white', ec='none', alpha=.86),
                arrowprops=(dict(arrowstyle='-', color='#63727c', lw=.8) if int(row.site_num)==57 else None))

# Overview extent and 20-km scale bar in projected metres.
minx,miny,maxx,maxy=county.total_bounds
ax.set_xlim(minx-8000,maxx+8000); ax.set_ylim(miny-9000,maxy+9000)
ax.set_aspect('equal'); ax.set_axis_off()
# Scale bar position is in lower-left, away from station labels.
sx=minx+15000; sy=miny+15000; bar=20000
ax.plot([sx,sx+bar],[sy,sy],color='#273746',lw=3,zorder=5)
ax.plot([sx,sx],[sy-800,sy+800],color='#273746',lw=1.5,zorder=5)
ax.plot([sx+bar,sx+bar],[sy-800,sy+800],color='#273746',lw=1.5,zorder=5)
ax.text(sx+bar/2,sy+1800,'20 km',ha='center',va='bottom',fontsize=8,color='#273746')
ax.text(.015,.018,'Washington · King County (FIPS 53033)\nSites shown at reported coordinates; overview only',
        transform=ax.transAxes,ha='left',va='bottom',fontsize=8.5,color='#3d4852',
        bbox=dict(boxstyle='round,pad=.3',fc='white',ec='#d7dcdf',alpha=.94))

legend_handles=[Line2D([0],[0],marker='o',linestyle='None',markersize=8,
                        markerfacecolor=color,markeredgecolor='white',label=label)
                for label,color in colors.items()]
ax.legend(handles=legend_handles,title='2024 observed calendar-day coverage',
          loc='upper right',frameon=True,framealpha=.96,fontsize=9,title_fontsize=9)
fig.suptitle('PM₂.₅ monitoring-site observation completeness · 2024',
             fontsize=16,fontweight='bold')
fig.text(.5,.012,
         'Completeness = unique dates with ≥1 reported non-null daily mean / 366 days. '
         'POCs counted together at each physical site; no interpolation.\n'
         'Source: supplied daily-observation table and county boundaries. '
         'Coverage is record presence, not data-quality, regulatory, or exposure assessment.',
         ha='center',va='bottom',fontsize=8.3,color='#35424a')
fig.savefig(OUT/'map.png',dpi=220,bbox_inches='tight',facecolor='white')
plt.close(fig)

# Stable, auditable site-level table; include values needed to reconstruct coverage.
export_cols=['site_num','latitude','longitude','pocs','source_records','observed_days',
             'days_expected','days_missing','completeness_pct','coverage_class','units','sample_durations']
site_summary[export_cols].sort_values('site_num').to_csv(OUT/'map_data.csv',index=False,float_format='%.6f')

# Reopen and validate outputs.
check=pd.read_csv(OUT/'map_data.csv')
assert len(check)==obs.site_num.nunique()
assert check.observed_days.between(0,EXPECTED_DAYS).all()
assert np.allclose(check.completeness_pct,100*check.observed_days/EXPECTED_DAYS)
assert set(check.coverage_class)==set(site_summary.coverage_class)
assert (OUT/'map.png').stat().st_size>10000
print(f"Created map.png and map_data.csv for {len(check)} physical sites; "
      f"{len(valid)} non-null source rows, {int(check.observed_days.sum())} unique site-days.")
print(check[['site_num','observed_days','completeness_pct','coverage_class']].to_string(index=False))
print('map bytes', (OUT/'map.png').stat().st_size)
print('versions pandas',pd.__version__,'geopandas',gpd.__version__,'matplotlib',plt.matplotlib.__version__)
