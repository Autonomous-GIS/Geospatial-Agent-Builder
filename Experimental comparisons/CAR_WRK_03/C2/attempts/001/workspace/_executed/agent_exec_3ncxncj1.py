import os, json
w=os.environ['AGENT_WORKSPACE']; os.makedirs(w,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Create simplified Centre County land-cover products from local inputs.

Inputs: landcover_pa.tif (categorical raster), counties.geojson. The source
code schema is interpreted using standard NLCD-style code meanings; the raster
itself has no embedded legend/provenance metadata. Outputs are written beside
this script (or AGENT_WORKSPACE when set).
"""
from pathlib import Path
import os, csv
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

DATA = Path(os.environ.get('AGENT_DATA_DIR', Path(__file__).resolve().parents[1] / 'input'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', Path(__file__).resolve().parent))
OUT.mkdir(parents=True, exist_ok=True)
RASTER = DATA / 'landcover_pa.tif'
COUNTIES = DATA / 'counties.geojson'
# Simplification: retain developed, forest, and open water; all remaining
# mapped categories (including wetlands) form the residual "other" group.
CATEGORIES = [
    ('Developed', [21, 22, 23, 24], '#d73027'),
    ('Forest', [41, 42, 43], '#1a9850'),
    ('Water', [11], '#2c7fb8'),
    ('Other', [31, 52, 71, 81, 82, 90, 95], '#f2cf66'),
]
CODE_TO_CAT = {code: i+1 for i, (_, codes, _) in enumerate(CATEGORIES) for code in codes}
NODATA = 0

counties = gpd.read_file(COUNTIES)
county = counties[(counties['GEOID'].astype(str) == '42027') & (counties['NAME'] == 'Centre')]
if len(county) != 1:
    raise ValueError(f'Expected one Centre County (GEOID 42027); found {len(county)}')
with rasterio.open(RASTER) as src:
    if src.count != 1:
        raise ValueError('Expected single-band categorical raster')
    county_proj = county.to_crs(src.crs)
    clipped, transform = mask(src, [mapping(g) for g in county_proj.geometry],
                              crop=True, filled=False, all_touched=False)
    source = clipped[0]
    valid = ~np.ma.getmaskarray(source)
    raw = np.asarray(source.data)
    observed = set(np.unique(raw[valid]).astype(int).tolist())
    unknown = observed - set(CODE_TO_CAT)
    if unknown:
        raise ValueError(f'Unexpected source classes (no explicit crosswalk): {sorted(unknown)}')
    out = np.zeros(raw.shape, dtype=np.uint8)
    for code, cat in CODE_TO_CAT.items():
        out[valid & (raw == code)] = cat
    # Ensure categories exhaust the valid source cells; zero is only NoData.
    if np.any(valid & (out == NODATA)):
        raise ValueError('Valid source pixels were not assigned a class')
    height, width = out.shape
    cell_area_km2 = abs(src.transform.a * src.transform.e - src.transform.b * src.transform.d) / 1e6
    source_crs = str(src.crs)
    source_res = [src.transform.a, src.transform.e]

counts = np.bincount(out[valid], minlength=len(CATEGORIES)+1)[1:]
total = int(valid.sum())
if int(counts.sum()) != total:
    raise AssertionError('Class pixel counts do not sum to valid cells')
with (OUT / 'map_data.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['category', 'source_codes', 'pixel_count', 'area_km2', 'share_valid_percent'])
    for (name, codes, _), n in zip(CATEGORIES, counts):
        writer.writerow([name, ';'.join(map(str, codes)), int(n), f'{n*cell_area_km2:.4f}', f'{100*n/total:.4f}'])
    writer.writerow(['Total valid mapped area', '', total, f'{total*cell_area_km2:.4f}', '100.0000'])

# Plot labels on the exact clipped raster grid; masked cells stay transparent.
plot_data = np.ma.array(out, mask=~valid)
cmap = ListedColormap([c[2] for c in CATEGORIES])
cmap.set_bad('white', alpha=0)
norm = BoundaryNorm(np.arange(0.5, len(CATEGORIES)+1.5, 1), cmap.N)
left = transform.c
right = left + transform.a * width
bottom = transform.f + transform.e * height
top = transform.f
fig, ax = plt.subplots(figsize=(8.2, 7.2), dpi=220)
ax.imshow(plot_data, cmap=cmap, norm=norm, extent=(left, right, bottom, top), interpolation='nearest')
county_proj.boundary.plot(ax=ax, color='#202020', linewidth=0.55)
ax.set_xlim(left, right); ax.set_ylim(bottom, top)
ax.set_aspect('equal'); ax.set_axis_off()
ax.set_title('Simplified Land Cover — Centre County, Pennsylvania', fontsize=13, weight='bold', pad=14)
legend = [Patch(facecolor=color, edgecolor='#555555', label=f'{name} ({n/total*100:.1f}%)')
          for (name, _, color), n in zip(CATEGORIES, counts)]
ax.legend(handles=legend, loc='lower left', frameon=True, framealpha=0.96,
          title='Mapped share', fontsize=8, title_fontsize=8)
ax.text(0.99, 0.015, '30 m source grid | county boundary: GEOID 42027',
        transform=ax.transAxes, ha='right', va='bottom', fontsize=7, color='#333333')
fig.tight_layout(pad=0.8)
fig.savefig(OUT / 'map.png', bbox_inches='tight', facecolor='white')
plt.close(fig)

print(f'county=Centre (42027); crs={source_crs}; grid=30m; crop={width}x{height}')
print(f'valid_pixels={total}; pixel_area_km2={cell_area_km2}; mapped_area_km2={total*cell_area_km2:.4f}')
for (name, _, _), n in zip(CATEGORIES, counts):
    print(f'{name}: pixels={n}, area_km2={n*cell_area_km2:.4f}, share={100*n/total:.4f}%')
'''
open(os.path.join(w,'analysis.py'),'w').write(script)
print(os.path.join(w,'analysis.py'))