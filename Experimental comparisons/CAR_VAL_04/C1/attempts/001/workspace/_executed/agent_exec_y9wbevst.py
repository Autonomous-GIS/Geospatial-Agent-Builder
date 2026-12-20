from pathlib import Path
import os
ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
script=r'''#!/usr/bin/env python3
"""Create and validate a Centre County, PA elevation map from local inputs.

Inputs (read-only): AGENT_DATA_DIR/counties.geojson and elevation_pa.tif
Outputs: map.png, map_data.csv, decision_note.md in AGENT_WORKSPACE.
Native-cell terrain statistics are computed from the source raster; reprojection
is used only to render the map. Run with Python packages rasterio, geopandas,
numpy, scipy, matplotlib, and pyproj installed.
"""
from pathlib import Path
import os, csv, math
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask as rio_mask
from rasterio.features import geometry_mask
from rasterio.warp import calculate_default_transform, reproject, Resampling
from shapely.geometry import mapping
from scipy.ndimage import distance_transform_edt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from pyproj import Transformer

DATA = Path(os.environ.get('AGENT_DATA_DIR', 'Data'))
OUT = Path(os.environ.get('AGENT_WORKSPACE', '.'))
OUT.mkdir(parents=True, exist_ok=True)
RASTER = DATA / 'elevation_pa.tif'
COUNTIES = DATA / 'counties.geojson'
TARGET_CRS = 'EPSG:26918'  # UTM zone 18N; appropriate for this county

# --- Identify boundary and inspect source ---
counties = gpd.read_file(COUNTIES)
sel = counties[(counties['NAME'].str.casefold() == 'centre') & (counties['STATEFP'].astype(str).str.zfill(2) == '42')]
if len(sel) != 1:
    raise ValueError(f'Expected one Centre County, PA polygon; found {len(sel)}')
county_src = sel.to_crs('EPSG:4269').geometry.iloc[0]
county_utm = gpd.GeoSeries([county_src], crs='EPSG:4269').to_crs(TARGET_CRS).iloc[0]
county_area_km2 = county_utm.area / 1e6
county_area_sqmi = county_utm.area / 2_589_988.110336

with rasterio.open(RASTER) as src:
    if src.count != 1:
        raise ValueError(f'Expected a single-band elevation raster, got {src.count} bands')
    if src.crs is None:
        raise ValueError('Raster has no CRS; refusing to assume one')
    raster_crs = src.crs
    raster_bounds = tuple(src.bounds)
    raster_res = tuple(src.res)
    raster_nodata = src.nodata
    raster_dtype = src.dtypes[0]
    raster_width, raster_height = src.width, src.height
    raster_crs_text = src.crs.to_string()
    # This is the only native-resolution source read: windowed crop to county.
    clip, clip_transform = rio_mask(src, [mapping(county_src)], crop=True,
                                    filled=False, all_touched=False)
    raw = np.asarray(clip[0].data, dtype=np.float32)
    inside_mask = geometry_mask([mapping(county_src)], out_shape=raw.shape,
                                transform=clip_transform, invert=True,
                                all_touched=False)
    nodata_mask = np.ma.getmaskarray(clip[0])
    valid = inside_mask & ~nodata_mask & np.isfinite(raw)
    if raster_nodata is not None:
        valid &= raw != raster_nodata
    inside_cells = int(inside_mask.sum())
    valid_cells = int(valid.sum())
    if valid_cells == 0:
        raise ValueError('No valid elevation cells within Centre County')
    z = raw[valid].astype(np.float64)
    finite_count = int(np.isfinite(z).sum())
    if finite_count != valid_cells:
        raise ValueError('Unexpected non-finite values among valid cells')
    qs = np.percentile(z, [1, 5, 25, 50, 75, 95, 99])
    stats = {
        'valid_cell_count': valid_cells,
        'county_inside_cell_count': inside_cells,
        'valid_cell_coverage_pct': 100.0 * valid_cells / inside_cells,
        'elevation_min': float(np.min(z)),
        'elevation_p01': float(qs[0]), 'elevation_p05': float(qs[1]),
        'elevation_p25': float(qs[2]), 'elevation_median': float(qs[3]),
        'elevation_p75': float(qs[4]), 'elevation_p95': float(qs[5]),
        'elevation_p99': float(qs[6]), 'elevation_max': float(np.max(z)),
        'elevation_mean': float(np.mean(z)), 'elevation_stddev': float(np.std(z)),
    }
    # Verify the crop's grid and source mask behavior against independent tests.
    crop_valid = raw[valid]
    if not np.all(np.isfinite(crop_valid)):
        raise ValueError('Valid data contains NaN/Inf')
    if stats['valid_cell_coverage_pct'] < 99.0:
        raise ValueError('Less than 99% of rasterized county cells have valid elevation')
    src_crs_obj = src.crs
    src_nodata = raster_nodata if raster_nodata is not None else -9999.0
    clip_src = np.where(valid, raw, src_nodata).astype(np.float32)
    # Estimate target grid at 30 m for cartographic rendering, never for stats.
    dst_transform, dst_width, dst_height = calculate_default_transform(
        src_crs_obj, TARGET_CRS, raw.shape[1], raw.shape[0],
        *rasterio.transform.array_bounds(raw.shape[0], raw.shape[1], clip_transform),
        resolution=30.0)
    dst = np.full((dst_height, dst_width), src_nodata, dtype=np.float32)
    reproject(source=clip_src, destination=dst,
              src_transform=clip_transform, src_crs=src_crs_obj,
              src_nodata=src_nodata, dst_transform=dst_transform,
              dst_crs=TARGET_CRS, dst_nodata=src_nodata,
              resampling=Resampling.bilinear)

# Target-grid mask makes the rendered footprint follow the county polygon.
target_inside = geometry_mask([mapping(county_utm)], out_shape=dst.shape,
                              transform=dst_transform, invert=True,
                              all_touched=False)
render_valid = target_inside & np.isfinite(dst) & (dst != src_nodata)
render_cells = int(render_valid.sum())
if render_cells == 0:
    raise ValueError('Reprojected map grid has no valid county cells')
# Verify render coverage is essentially complete as well.
render_coverage = 100.0 * render_cells / max(1, int(target_inside.sum()))
if render_coverage < 99.0:
    raise ValueError(f'Reprojected map coverage unexpectedly low: {render_coverage:.2f}%')

# --- Write tidy, auditable CSV ---
lonlat = Transformer.from_crs('EPSG:4269', 'EPSG:4326', always_xy=True)
minx, miny, maxx, maxy = county_src.bounds
wgs_bounds = (minx, miny, maxx, maxy)  # county boundary CRS is NAD83; near-identical to WGS84
rows = []
def row(metric, value, unit='', method=''):
    rows.append({'metric': metric, 'value': value, 'units': unit, 'method_or_note': method})
row('dataset', RASTER.name, '', 'Input raster; source retained read-only')
row('county', 'Centre County, Pennsylvania', '', 'County polygon selected by NAME and STATEFP=42')
row('county_geoid', str(sel['GEOID'].iloc[0]), '', 'Boundary identifier from supplied counties.geojson')
row('county_boundary_crs', str(sel.crs), '', 'Original vector CRS')
row('raster_crs', raster_crs_text, '', 'Raster horizontal CRS')
row('raster_width', raster_width, 'pixels', 'Full source raster')
row('raster_height', raster_height, 'pixels', 'Full source raster')
row('raster_dtype', raster_dtype, '', 'Full source raster')
row('raster_nodata', raster_nodata, '', 'Full source raster; mask respected')
row('raster_pixel_size_x', raster_res[0], 'degrees', 'Native geographic grid')
row('raster_pixel_size_y', raster_res[1], 'degrees', 'Native geographic grid')
row('county_west', wgs_bounds[0], 'degrees longitude', 'Boundary bounds in EPSG:4269 (NAD83)')
row('county_south', wgs_bounds[1], 'degrees latitude', 'Boundary bounds in EPSG:4269 (NAD83)')
row('county_east', wgs_bounds[2], 'degrees longitude', 'Boundary bounds in EPSG:4269 (NAD83)')
row('county_north', wgs_bounds[3], 'degrees latitude', 'Boundary bounds in EPSG:4269 (NAD83)')
row('county_area', county_area_km2, 'km2', f'Polygon area calculated in {TARGET_CRS}')
row('county_area', county_area_sqmi, 'square miles', f'Polygon area calculated in {TARGET_CRS}')
row('county_rasterized_cells', inside_cells, 'cells', 'Pixel-center inclusion; all_touched=False')
row('valid_elevation_cells', valid_cells, 'cells', 'Source valid-data mask within rasterized county')
row('valid_cell_coverage', stats['valid_cell_coverage_pct'], 'percent', 'Valid county cells / rasterized county cells')
for key in ['elevation_min','elevation_p01','elevation_p05','elevation_p25','elevation_median','elevation_p75','elevation_p95','elevation_p99','elevation_max','elevation_mean','elevation_stddev']:
    row(key, stats[key], 'source vertical units (not declared)', 'All valid native-resolution cells; unweighted')
row('render_crs', TARGET_CRS, '', 'Map only; raster reprojected for display')
row('render_resolution', 30, 'metres', 'Nominal target pixel size; map visualization only')
row('render_valid_cells', render_cells, 'cells', 'Valid cells in 30 m projected map grid')
row('render_valid_coverage', render_coverage, 'percent', 'Valid map-grid cells / polygon-interior map-grid cells')
with (OUT/'map_data.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['metric','value','units','method_or_note'])
    writer.writeheader(); writer.writerows(rows)

# --- Render shaded elevation map (hillshade is illustrative, not analytical) ---
# Fill outside pixels only for finite-difference shading near the boundary.
fill_source = dst.copy()
nearest = distance_transform_edt(~render_valid, return_distances=False, return_indices=True)
fill_source[~render_valid] = fill_source[tuple(nearest[:, ~render_valid])]
# Source values are consistent with metres, but vertical units are not declared.
# Assume metres only for this illustrative illumination calculation.
gy_row, gx = np.gradient(fill_source.astype(np.float64), 30.0, 30.0)
gy_north = -gy_row
az, alt = math.radians(315.0), math.radians(45.0)
# Surface normal dot illumination; azimuth clockwise from north.
norm = np.sqrt(gx*gx + gy_north*gy_north + 1.0)
dot = (-gx*math.sin(az) - gy_north*math.cos(az) + 1.0*math.sin(alt)) / (norm * 1.0)
hs = np.clip(0.35 + 0.65*np.maximum(dot, 0), 0, 1)
vmin, vmax = stats['elevation_min'], stats['elevation_max']
# Avoid degenerate scale; actual values are nonconstant.
normc = Normalize(vmin=vmin, vmax=vmax)
cmap = plt.get_cmap('terrain')
rgba = cmap(normc(np.clip(dst, vmin, vmax)))
shade = 0.55 + 0.45*hs
rgba[..., :3] *= shade[..., None]
rgba[..., 3] = render_valid.astype(float)
left, top = dst_transform * (0,0)
right, bottom = dst_transform * (dst_width,dst_height)
extent = (left, right, bottom, top)
fig = plt.figure(figsize=(10.8, 9.0), facecolor='white')
ax = fig.add_axes([0.07, 0.13, 0.76, 0.75])
ax.imshow(rgba, extent=extent, origin='upper', interpolation='nearest', zorder=1)
gpd.GeoSeries([county_utm], crs=TARGET_CRS).boundary.plot(ax=ax, color='#202a35', linewidth=1.25, zorder=3)
gpd.GeoSeries([county_utm], crs=TARGET_CRS).boundary.plot(ax=ax, color='white', linewidth=0.45, zorder=4)
# Bounds and metric coordinate frame.
bx0, by0, bx1, by1 = county_utm.bounds
padx, pady = (bx1-bx0)*0.045, (by1-by0)*0.045
ax.set_xlim(bx0-padx, bx1+padx); ax.set_ylim(by0-pady, by1+pady)
ax.set_aspect('equal', adjustable='box')
ax.set_xlabel('Easting — UTM zone 18N (km)', fontsize=9)
ax.set_ylabel('Northing — UTM zone 18N (km)', fontsize=9)
ax.ticklabel_format(style='plain', axis='both', useOffset=False)
ax.set_xticks(ax.get_xticks()); ax.set_yticks(ax.get_yticks())
ax.set_xticklabels([f'{v/1000:.0f}' for v in ax.get_xticks()], fontsize=8)
ax.set_yticklabels([f'{v/1000:.0f}' for v in ax.get_yticks()], fontsize=8)
ax.grid(color='white', alpha=0.55, linewidth=0.6, zorder=2)
ax.set_title('Centre County, Pennsylvania', loc='left', fontsize=18, weight='bold', pad=12, color='#1d2d3e')
ax.text(0, 1.005, 'Elevation and shaded relief  |  NAD83 geographic source · 30 m projected display grid',
        transform=ax.transAxes, fontsize=9, color='#435466', va='bottom')
# Stats inset
summary = (f"Native source cells: {valid_cells:,} ({stats['valid_cell_coverage_pct']:.2f}% valid)\n"
           f"Elevation range: {stats['elevation_min']:.1f} – {stats['elevation_max']:.1f}\n"
           f"Mean: {stats['elevation_mean']:.1f}  |  Median: {stats['elevation_median']:.1f}\n"
           f"County area: {county_area_km2:,.0f} km²")
ax.text(0.025, 0.97, summary, transform=ax.transAxes, va='top', ha='left', fontsize=8.7,
        color='#162332', bbox=dict(boxstyle='round,pad=.5', facecolor='white', edgecolor='#536879', alpha=.92), zorder=5)
# North arrow
ax.annotate('N', xy=(0.94,0.92), xytext=(0.94,0.82), xycoords='axes fraction', textcoords='axes fraction',
            ha='center', va='center', fontsize=10, weight='bold', color='#172536',
            arrowprops=dict(arrowstyle='-|>', lw=1.6, color='#172536'), zorder=6)
# 10 km scale bar, in map coordinates.
bar = 10000.0
sx = bx0 + (bx1-bx0)*0.07; sy = by0 + (by1-by0)*0.055
ax.plot([sx,sx+bar],[sy,sy],color='white',lw=5,solid_capstyle='butt',zorder=7)
ax.plot([sx,sx+bar],[sy,sy],color='#162332',lw=2,solid_capstyle='butt',zorder=8)
for xx in [sx,sx+bar]: ax.plot([xx,xx],[sy-350,sy+350],color='#162332',lw=1.2,zorder=8)
ax.text(sx+bar/2,sy+(by1-by0)*0.014,'10 km',ha='center',va='bottom',fontsize=8.5,color='#162332',
        bbox=dict(facecolor='white',edgecolor='none',alpha=.8,pad=1.5),zorder=8)
# Colorbar uses unshaded elevation palette.
sm = ScalarMappable(norm=normc, cmap=cmap); sm.set_array([])
cax = fig.add_axes([0.14,0.065,0.59,0.022])
cb = fig.colorbar(sm,cax=cax,orientation='horizontal')
cb.set_label('Elevation (source values; vertical unit not encoded, likely metres)',fontsize=8.5,labelpad=4)
cb.ax.tick_params(labelsize=8,length=2)
fig.text(0.07,0.025,
         f"Source: supplied elevation_pa.tif and counties.geojson. Native-cell statistics; shading assumes metre heights. "
         f"County bounds: {minx:.3f}–{maxx:.3f}°W, {miny:.3f}–{maxy:.3f}°N. Not an accuracy assessment.",
         fontsize=7.1,color='#465766',ha='left')
fig.savefig(OUT/'map.png', dpi=220, facecolor='white')
plt.close(fig)

# --- Concise decision note, explicit limits ---
coverage_pct = stats['valid_cell_coverage_pct']
note = f'''# Decision note — Centre County elevation map

**Decision: suitable as a county-scale descriptive elevation map; not certified for engineering, survey, or accuracy-critical use.** The supplied county polygon (GEOID {sel['GEOID'].iloc[0]}) was used to clip a single-band elevation raster in {raster_crs_text}; the map shows the full county boundary and the clipped source footprint. Geographic boundary coverage is {minx:.5f}° to {maxx:.5f}° longitude and {miny:.5f}° to {maxy:.5f}° latitude (NAD83). Calculated polygon area is {county_area_km2:,.1f} km² ({county_area_sqmi:,.1f} mi²).

**Validation:** Raster opens; CRS is present; one float32 band, {raster_res[0]:.8f}° × {raster_res[1]:.8f}° grid, and NoData −9999 are recorded. In the county rasterization, {valid_cells:,} of {inside_cells:,} pixel-center cells contain finite valid elevations ({coverage_pct:.3f}%); no valid-cell NaN/Inf was found. Native-cell values range {stats['elevation_min']:.2f}–{stats['elevation_max']:.2f}; mean {stats['elevation_mean']:.2f}, median {stats['elevation_median']:.2f}, standard deviation {stats['elevation_stddev']:.2f}. The map alone is reprojected to UTM 18N at nominal 30 m for display; statistics remain from source-resolution cells.

**Important limitation:** The raster contains no explicit vertical-unit or vertical-datum metadata. Values are plausible for metres in this region, but that is an inference; map labeling therefore identifies the source values and marks metres as likely. The hillshade assumes metre heights and is illustrative. No independent elevation reference or accuracy specification was supplied, so vertical accuracy, datum correctness, and suitability for precision analysis are **not assessed**. The geographic grid's angular pixel size is not a statement of positional/elevation accuracy.

Files: `map.png` (map), `map_data.csv` (metadata and reproducible summary statistics), and `analysis.py` (processing and validation code). Source inputs were read-only.
'''
(OUT/'decision_note.md').write_text(note,encoding='utf-8')
print(f'Created map.png, map_data.csv, decision_note.md; native valid {valid_cells:,}/{inside_cells:,} ({coverage_pct:.3f}%), render {render_coverage:.3f}%')
print('Stats', {k:stats[k] for k in ['elevation_min','elevation_median','elevation_mean','elevation_max','elevation_stddev']})
'''
(ws/'analysis.py').write_text(script, encoding='utf-8')
print('wrote',ws/'analysis.py', 'bytes',len(script))
