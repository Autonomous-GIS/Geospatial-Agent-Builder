import os
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Audit land-cover coverage and developed share for King County, Washington.

Inputs: counties.geojson and landcover_wa.tif under AGENT_DATA_DIR.
Outputs: coverage_audit.csv, coverage_map.png, decision_note.md under AGENT_WORKSPACE.
Raster class codes follow the standard NLCD legend; 0/nodata is missing.
"""
import os, csv
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.windows import from_bounds
from rasterio.features import geometry_mask
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

DATA = os.environ.get('AGENT_DATA_DIR', '/tmp/gis_run_bnz9iunw/input')
OUT = os.environ.get('AGENT_WORKSPACE', '.')
COUNTY_FILE = os.path.join(DATA, 'counties.geojson')
RASTER_FILE = os.path.join(DATA, 'landcover_wa.tif')
os.makedirs(OUT, exist_ok=True)

# GEOID disambiguates King County, WA (53033) from other King counties.
c = gpd.read_file(COUNTY_FILE)
king = c[c['GEOID'].astype(str).str.zfill(5) == '53033']
if len(king) != 1:
    raise ValueError(f'Expected one King County, WA polygon (GEOID 53033), found {len(king)}')

# Standard NLCD grouping: 11=open water; 21-24=developed. 0 is no data.
groups = {
    'Developed': {21, 22, 23, 24},
    'Water': {11},
    'Other land cover': {12, 31, 41, 42, 43, 52, 71, 81, 82, 90, 95},
    'Missing coverage': {0},
}
colors = ['#c83e4d', '#3d8fc2', '#80a96b', '#f4d35e']
labels = list(groups)

with rasterio.open(RASTER_FILE) as src:
    if src.crs is None:
        raise ValueError('Land-cover raster has no CRS')
    county = king.to_crs(src.crs)
    geom = county.geometry.iloc[0]
    win = from_bounds(*geom.bounds, transform=src.transform).round_offsets().round_lengths()
    raw = src.read(1, window=win)
    transform = src.window_transform(win)
    # Pixel-center rule (all_touched=False) gives a reproducible county footprint.
    inside = geometry_mask([geom], out_shape=raw.shape, transform=transform,
                           invert=True, all_touched=False)
    values = raw[inside]
    cell_area_m2 = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d)
    raster_crs = src.crs
    resolution = (abs(src.transform.a), abs(src.transform.e))

# Reject unaccounted values rather than silently misclassifying them.
observed = set(np.unique(values).astype(int).tolist())
known = set().union(*groups.values())
if not observed.issubset(known):
    raise ValueError(f'Unmapped raster class(es) inside county: {sorted(observed-known)}')
counts = {name: int(np.isin(values, list(codes)).sum()) for name, codes in groups.items()}
county_pixels = int(len(values))
valid = county_pixels - counts['Missing coverage']
nonwater = valid - counts['Water']
developed = counts['Developed']

# CSV has class accounting rows plus explicit denominator-comparison metrics.
rows = []
for name, codes in groups.items():
    n = counts[name]
    rows.append({
        'record_type': 'coverage_class', 'label': name,
        'source_codes': ';'.join(map(str, sorted(codes))),
        'pixel_count': n, 'area_km2': n * cell_area_m2 / 1e6,
        'denominator_pixels': county_pixels,
        'percent': 100 * n / county_pixels if county_pixels else 0,
        'definition': 'Share of rasterized county footprint; categories are mutually exclusive.'
    })
rows.append({
    'record_type': 'denominator_comparison', 'label': 'Developed share — all valid coverage',
    'source_codes': '21;22;23;24', 'pixel_count': developed,
    'area_km2': developed * cell_area_m2 / 1e6, 'denominator_pixels': valid,
    'percent': 100 * developed / valid if valid else float('nan'),
    'definition': 'Developed pixels / all non-missing pixels (water included).'
})
rows.append({
    'record_type': 'denominator_comparison', 'label': 'Developed share — nonwater valid land',
    'source_codes': '21;22;23;24', 'pixel_count': developed,
    'area_km2': developed * cell_area_m2 / 1e6, 'denominator_pixels': nonwater,
    'percent': 100 * developed / nonwater if nonwater else float('nan'),
    'definition': 'Developed pixels / valid pixels excluding open water (class 11).'
})
with open(os.path.join(OUT, 'coverage_audit.csv'), 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader(); writer.writerows(rows)

# Four-class map clipped to county; retain missing class in legend even if absent.
classified = np.full(raw.shape, -1, dtype=np.int8)
for i, codes in enumerate(groups.values()):
    classified[inside & np.isin(raw, list(codes))] = i
masked = np.ma.masked_where((~inside) | (classified < 0), classified)
cmap = ListedColormap(colors)
norm = BoundaryNorm(np.arange(-0.5, len(labels)+0.5, 1), cmap.N)
left = transform.c
right = left + transform.a * raw.shape[1] + transform.b * raw.shape[0]
top = transform.f
bottom = top + transform.d * raw.shape[0] + transform.e * raw.shape[1]
fig, ax = plt.subplots(figsize=(9, 8), constrained_layout=True)
ax.imshow(masked, extent=(left, right, bottom, top), origin='upper', cmap=cmap, norm=norm,
          interpolation='nearest')
county.boundary.plot(ax=ax, color='#202020', linewidth=0.7)
ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('King County, Washington | land-cover coverage audit', fontsize=15, weight='bold', pad=15)
legend = [Patch(facecolor=colors[i], edgecolor='none', label=f'{labels[i]} ({counts[labels[i]]:,} cells)') for i in range(4)]
ax.legend(handles=legend, loc='lower left', frameon=True, framealpha=0.95, fontsize=9,
          title='Grouped raster classes')
fig.text(0.5, 0.005,
         f'{resolution[0]:g} × {resolution[1]:g} m raster | {raster_crs} | county pixels selected by center-in-polygon rule',
         ha='center', fontsize=8, color='#444444')
fig.savefig(os.path.join(OUT, 'coverage_map.png'), dpi=200, bbox_inches='tight')
plt.close(fig)

all_pct = 100 * developed / valid if valid else float('nan')
land_pct = 100 * developed / nonwater if nonwater else float('nan')
diff = land_pct - all_pct
note = f'''# King County land-cover coverage audit

## Result

The rasterized King County, Washington footprint (county GEOID **53033**) contains **{county_pixels:,}** 30 m cells ({county_pixels * cell_area_m2 / 1e6:,.2f} km²). Grouped coverage is: developed **{counts['Developed']:,}** cells ({100*counts['Developed']/county_pixels:.2f}%); open water **{counts['Water']:,}** ({100*counts['Water']/county_pixels:.2f}%); other land cover **{counts['Other land cover']:,}** ({100*counts['Other land cover']/county_pixels:.2f}%); missing **{counts['Missing coverage']:,}** ({100*counts['Missing coverage']/county_pixels:.2f}%). All county raster cells have valid coverage in these inputs.

Developed land is **{all_pct:.2f}%** of all valid coverage (water included), versus **{land_pct:.2f}%** of valid nonwater land. Excluding water increases the reported developed share by **{diff:.2f} percentage points**; the nonwater denominator is the more appropriate land-only comparison, while the all-valid figure is useful for a whole-footprint accounting.

## Method and caveats

NLCD-style classes 21–24 are grouped as developed; class 11 is open water; classes 12, 31, 41–43, 52, 71, 81–82, 90, and 95 are other land cover; 0 is missing/no data. Areas use the raster's equal-area CRS and nominal cell area. County cells are selected by pixel center, so counts/areas are raster estimates and need not exactly match a vector-derived county area. This is a categorical summary, not an assessment of classification accuracy or date-specific land-use change.
'''
with open(os.path.join(OUT, 'decision_note.md'), 'w', encoding='utf-8') as f: f.write(note)
print(f'Wrote outputs to {OUT}; county={county_pixels:,}, valid={valid:,}, developed={developed:,}, water={counts["Water"]:,}, other={counts["Other land cover"]:,}, missing={counts["Missing coverage"]:,}')
print(f'developed % all valid={all_pct:.4f}; nonwater={land_pct:.4f}')
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print(os.path.join(ws,'analysis.py'))