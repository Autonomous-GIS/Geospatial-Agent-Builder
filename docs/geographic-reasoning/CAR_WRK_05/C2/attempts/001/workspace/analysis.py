#!/usr/bin/env python3
"""Create King County 2024 PM2.5 site-summary and categorical land-cover maps.
Inputs: AGENT_DATA_DIR/{pm25_daily.csv,counties.geojson,landcover_wa.tif}
Outputs: AGENT_WORKSPACE/{monitor_map.png,landcover_context_map.png,mapped_values.csv,decision_note.md}
No network access or spatial interpolation is used.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

DATA = Path(os.environ.get('AGENT_DATA_DIR', Path(__file__).resolve().parent.parent / 'input'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
DAILY = DATA / 'pm25_daily.csv'
COUNTIES = DATA / 'counties.geojson'
RASTER = DATA / 'landcover_wa.tif'

# Standard NLCD-style class labels/colors. Raster tags do not identify product/year.
CLASSES = {
    11: ('Open water', '#5b8db8'), 12: ('Perennial ice/snow', '#dce9f2'),
    21: ('Developed, open space', '#f3c9b7'), 22: ('Developed, low intensity', '#ee987f'),
    23: ('Developed, medium intensity', '#df604c'), 24: ('Developed, high intensity', '#a92332'),
    31: ('Barren land', '#b9a98f'), 41: ('Deciduous forest', '#68a56a'),
    42: ('Evergreen forest', '#28734b'), 43: ('Mixed forest', '#79a886'),
    52: ('Shrub/scrub', '#c4b64b'), 71: ('Grassland/herbaceous', '#d9d28a'),
    81: ('Pasture/hay', '#d7b66c'), 82: ('Cultivated crops', '#c99b47'),
    90: ('Woody wetlands', '#6f9d91'), 95: ('Emergent herbaceous wetlands', '#9ec8bb')
}
COLOR = {code: color for code, (_, color) in CLASSES.items()}

# County geometry and local projected analysis extent.
cnty = gpd.read_file(COUNTIES)
if cnty.crs is None:
    raise ValueError('County geometry has no CRS')
king = cnty.loc[cnty['GEOID'].astype(str).str.zfill(5).eq('53033')].copy()
if len(king) != 1:
    raise ValueError(f'Expected one King County polygon, got {len(king)}')
king = king.to_crs('EPSG:5070')
king_geom = king.geometry.iloc[0]
region = king_geom.buffer(25000)  # descriptive map context, not an exposure buffer
xmin, ymin, xmax, ymax = region.bounds
nearby = cnty.to_crs('EPSG:5070')
nearby = nearby[nearby.geometry.intersects(region)].copy()

# Select King County calendar-2024 daily-duration records only. Average multiple
# qualifying records on a site/date before computing equal-weight mean site-days.
df = pd.read_csv(DAILY, low_memory=False)
for col in ['state_fips', 'county_fips', 'site_num']:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df['date_local'] = pd.to_datetime(df['date_local'], errors='coerce')
sel = df[(df.state_fips == 53) & (df.county_fips == 33) &
         (df.date_local >= '2024-01-01') & (df.date_local < '2025-01-01') &
         df.sample_duration.isin(['24 HOUR', '24-HR BLK AVG'])].copy()
sel['pm25_daily_mean'] = pd.to_numeric(sel['pm25_daily_mean'], errors='coerce')
sel = sel.dropna(subset=['site_num', 'latitude', 'longitude', 'pm25_daily_mean', 'date_local'])
# Fail on mixed/unexpected units rather than silently combining incompatible values.
units = sorted(sel.units.dropna().astype(str).unique())
if units != ['Micrograms/cubic meter (LC)']:
    raise ValueError(f'Unexpected or mixed units in selected records: {units}')
site_keys = ['state_fips', 'county_fips', 'site_num']
# Verify that each site has one recorded coordinate and one unit.
coord_n = sel.groupby(site_keys)[['latitude', 'longitude']].nunique().max(axis=1)
if (coord_n > 1).any():
    raise ValueError('A site identifier has inconsistent coordinates')
daily = (sel.groupby(site_keys + ['date_local'], as_index=False)
         .agg(daily_pm25=('pm25_daily_mean', 'mean'),
              qualifying_records=('pm25_daily_mean', 'size')))
site_meta = sel.groupby(site_keys, as_index=False).agg(
    latitude=('latitude', 'first'), longitude=('longitude', 'first'))
summary = daily.groupby(site_keys, as_index=False).agg(
    n_site_days=('daily_pm25', 'size'),
    mean_pm25=('daily_pm25', 'mean'), min_daily_pm25=('daily_pm25', 'min'),
    max_daily_pm25=('daily_pm25', 'max'),
    first_date=('date_local', 'min'), last_date=('date_local', 'max'))
summary = summary.merge(site_meta, on=site_keys, validate='one_to_one')
summary.insert(0, 'site_id', summary.site_num.astype(int).astype(str))
summary['units'] = 'µg/m³ (LC)'
summary['summary_definition'] = 'Mean of site-day means; 24 HOUR and 24-HR BLK AVG; duplicate qualifying records averaged within date'
summary = summary[['site_id', 'state_fips', 'county_fips', 'latitude', 'longitude',
                   'first_date', 'last_date', 'n_site_days', 'mean_pm25',
                   'min_daily_pm25', 'max_daily_pm25', 'units', 'summary_definition']]
if len(summary) != 4:
    print(f'NOTICE: expected four sites based on inspected input; found {len(summary)}')

# Confirm physical-site count and coordinate location against county boundary.
pts = gpd.GeoDataFrame(summary.copy(), geometry=gpd.points_from_xy(summary.longitude, summary.latitude), crs='EPSG:4326').to_crs('EPSG:5070')
inside = pts.geometry.apply(lambda p: king_geom.covers(p))
if not inside.all():
    raise ValueError('At least one mapped monitoring coordinate is outside King County')
summary.to_csv(OUT / 'mapped_values.csv', index=False, float_format='%.4f')

# Shared extent/context. Avoid any surface or interpolation on the monitor map.
fig, ax = plt.subplots(figsize=(10.5, 8.0))
fig.subplots_adjust(left=.06, right=.96, top=.88, bottom=.08)
nearby.boundary.plot(ax=ax, color='#9aa3aa', linewidth=.65, zorder=2)
king.boundary.plot(ax=ax, color='#202a33', linewidth=1.8, zorder=3)
sc = ax.scatter(pts.geometry.x, pts.geometry.y, c=summary.mean_pm25,
                cmap='viridis', vmin=summary.mean_pm25.min(), vmax=summary.mean_pm25.max(),
                s=105, edgecolor='white', linewidth=1.2, zorder=6)
# Symbols intentionally remain one per physical site, not per record/channel.
# Site IDs are labelled in the inset; suppress overlapping labels on the county-wide view.
ax.set_xlim(xmin, xmax); ax.set_ylim(ymin, ymax); ax.set_aspect('equal')
ax.set_axis_off()
ax.set_title('2024 PM₂.₅ monitoring sites | King County, Washington', loc='left', fontsize=16, weight='bold', pad=15)
ax.text(.01, .99, 'Symbols show measured site-year means; no values are estimated between sites.',
        transform=ax.transAxes, va='top', fontsize=9, color='#36434e')
cb = fig.colorbar(sc, ax=ax, fraction=.035, pad=.025, shrink=.68)
cb.set_label('Mean of recorded 24-hour site-day means (µg/m³, LC)')
# Add a Seattle-area inset so tightly grouped sites remain distinguishable.
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
ins = inset_axes(ax, width='34%', height='34%', loc='lower left', borderpad=1.4)
ins.set_facecolor('white')
nearby.boundary.plot(ax=ins, color='#b6bec4', linewidth=.55, zorder=1)
king.boundary.plot(ax=ins, color='#34424d', linewidth=.75, zorder=2)
ins.scatter(pts.geometry.x, pts.geometry.y, c=summary.mean_pm25, cmap='viridis',
            vmin=summary.mean_pm25.min(), vmax=summary.mean_pm25.max(),
            s=64, edgecolor='white', linewidth=.8, zorder=4)
for x, y, sid in zip(pts.geometry.x, pts.geometry.y, summary.site_id):
    ins.annotate(sid, (x, y), xytext=(4, 3), textcoords='offset points', fontsize=7, weight='bold', zorder=5)
cx, cy = pts.geometry.x.mean(), pts.geometry.y.mean()
ins.set_xlim(cx-9000, cx+9000); ins.set_ylim(cy-9000, cy+9000)
ins.set_aspect('equal', adjustable='box')
ins.set_title('Seattle-area detail | site IDs', fontsize=8, pad=3)
ins.set_xticks([]); ins.set_yticks([]); ins.set_xlabel(''); ins.set_ylabel('')
# 20-km scale bar, anchored near lower-right of map.
barx = xmin + .70*(xmax-xmin); bary = ymin + .055*(ymax-ymin)
ax.plot([barx, barx+20000], [bary, bary], color='#26343d', lw=2.2, zorder=8)
ax.plot([barx,barx],[bary-1200,bary+1200], color='#26343d', lw=1.4, zorder=8)
ax.plot([barx+20000,barx+20000],[bary-1200,bary+1200], color='#26343d', lw=1.4, zorder=8)
ax.text(barx+10000,bary+2400,'20 km',ha='center',va='bottom',fontsize=8)
fig.savefig(OUT/'monitor_map.png', dpi=220, facecolor='white')
plt.close(fig)

# Read native categorical raster window. No reprojection, resampling or class interpolation.
with rasterio.open(RASTER) as src:
    if src.crs is None or src.crs.to_epsg() != 5070:
        raise ValueError(f'Expected source land-cover raster in EPSG:5070, got {src.crs}')
    win = from_bounds(xmin, ymin, xmax, ymax, transform=src.transform).round_offsets().round_lengths()
    arr = src.read(1, window=win)
    win_bounds = src.window_bounds(win)
    nodata = src.nodata
    px = abs(src.transform.a); py = abs(src.transform.e)
    if abs(px-30) > .01 or abs(py-30) > .01:
        raise ValueError(f'Expected native 30-m grid, got {px} x {py}')
# Explicit transparent NoData; preserve class codes pixel for pixel.
rgba = np.zeros((*arr.shape, 4), dtype=np.uint8)
for code, color in COLOR.items():
    rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
    rgba[arr == code, :3] = rgb
    rgba[arr == code, 3] = 255
valid = set(np.unique(arr).tolist()) - {int(nodata) if nodata is not None else -9999}
unknown = valid - set(CLASSES)
if unknown:
    raise ValueError(f'Unexpected land-cover class codes: {sorted(unknown)}')
fig, ax = plt.subplots(figsize=(11, 9))
fig.subplots_adjust(left=.06, right=.97, top=.88, bottom=.27)
ax.imshow(rgba, extent=win_bounds, origin='upper', interpolation='nearest', zorder=0)
nearby.boundary.plot(ax=ax, color='#737d84', linewidth=.65, zorder=2)
king.boundary.plot(ax=ax, color='#19262e', linewidth=1.65, zorder=3)
ax.scatter(pts.geometry.x, pts.geometry.y, marker='o', s=66, facecolor='#171717',
           edgecolor='white', linewidth=.8, zorder=5, label='2024 monitor site')
ax.set_xlim(xmin, xmax); ax.set_ylim(ymin, ymax); ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('Developed-land context around King County monitoring sites', loc='left', fontsize=16, weight='bold', pad=15)
ax.text(.01, .99, '30 m categorical land cover; county borders and site locations overlaid. Developed classes emphasized.',
        transform=ax.transAxes, va='top', fontsize=9, color='#26343d',
        bbox=dict(facecolor='white', alpha=.82, edgecolor='none', pad=3))
handles = [Patch(facecolor=COLOR[c], edgecolor='white', label=f'{c}  {CLASSES[c][0]}') for c in sorted(CLASSES)]
handles += [Patch(facecolor='white', edgecolor='#777', label='0  NoData (transparent)'),
            Line2D([0],[0], marker='o', color='none', markerfacecolor='#171717', markeredgecolor='white', markersize=7, label='2024 monitoring site')]
ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(.5, -.035), ncol=3,
          fontsize=7.6, frameon=False, columnspacing=1.5, handlelength=1.2)
fig.savefig(OUT/'landcover_context_map.png', dpi=220, facecolor='white')
plt.close(fig)
# Reproducible decision note, generated from the same summaries and raster checks.
site_lines = "; ".join(
    f"site {r.site_id}, {r.mean_pm25:.2f} ({int(r.n_site_days)} days)"
    for r in summary.itertuples())
note = f"""# Decision note: King County PM2.5 and land-cover maps

## What is mapped
`monitor_map.png` shows {len(summary)} unique King County (WA FIPS 53033) monitoring sites with 2024 site-year averages and a Seattle-area inset. The average is the equal-weight mean of site-day values from records labeled `24 HOUR` or `24-HR BLK AVG`; where both qualifying records occur on one site/date, they are averaged first. Hourly records are excluded to avoid mixing hourly and daily supports. Values are in µg/m³ (LC), from the supplied `pm25_daily_mean` field. Site means and support: {site_lines}. `mapped_values.csv` provides coordinates, dates, counts, method, and additional daily-value ranges.

`landcover_context_map.png` uses the supplied {px:g} m categorical raster over King County and a 25 km county-context extent. Codes 21–24 highlight developed classes; other mapped classes are differentiated in the legend. Class labels are standard NLCD-style interpretations, not verified product metadata.

## Interpretation and limits
The PM2.5 map plots observed site summaries only. Blank geography means no displayed monitor value, not clean air or a low concentration; no interpolation, exposure surface, or pollution inference from land cover is made. The sites are concentrated around Seattle, leaving most of King County without direct mapped site support. The inset separates nearby locations. Site-year means conceal day-to-day and within-site variation; counts are observed site-days, not a claim of complete instrument uptime or regulatory completeness.

The land-cover raster has EPSG:5070, a {px:g} m grid, and NoData code {nodata:g}; its product/source and observation year are absent from supplied metadata, so it cannot be confirmed as 2024 cover. It is context only, not an exposure buffer or dispersion model. No monitor QA, calibration, or instrument metadata were supplied; results inherit the source data's uncertainties.
"""
(OUT / 'decision_note.md').write_text(note)
print(f'Created maps, CSV, and note: {len(summary)} sites; site-day counts {summary.set_index("site_id").n_site_days.to_dict()}; classes {sorted(valid)}; raster NoData={nodata}')
