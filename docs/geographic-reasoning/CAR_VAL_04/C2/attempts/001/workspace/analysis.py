#!/usr/bin/env python3
"""Create descriptive elevation map and statistics for Centre County, PA.

Run with AGENT_DATA_DIR and AGENT_WORKSPACE set. Does not modify source data.
Terrain values are deliberately kept in source numeric units because the input
has no documented vertical unit/datum or surface definition.
"""
import os, csv, math, hashlib
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from rasterio.features import geometry_mask, rasterize
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from shapely.geometry import mapping
from pyproj import Geod
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib
import pyproj
from matplotlib.ticker import FuncFormatter

DATA = os.environ['AGENT_DATA_DIR']
OUT = os.environ['AGENT_WORKSPACE']
DEM = os.path.join(DATA, 'elevation_pa.tif')
COUNTIES = os.path.join(DATA, 'counties.geojson')
CSV_OUT = os.path.join(OUT, 'map_data.csv')
PNG_OUT = os.path.join(OUT, 'map.png')

county_all = gpd.read_file(COUNTIES)
selected = county_all[county_all['NAME'].astype(str).str.casefold().eq('centre')].copy()
if len(selected) != 1:
    raise ValueError(f'Expected exactly one Centre county feature, found {len(selected)}')
county_area_geom = selected.to_crs('EPSG:4269').geometry.iloc[0]
geom_src = mapping(county_area_geom)

with rasterio.open(DEM) as src:
    if src.crs is None:
        raise ValueError('DEM has no CRS')
    if src.count < 1:
        raise ValueError('DEM contains no bands')
    # Use a geometry mask in the source grid and retain the source's nodata mask.
    clipped, src_transform = mask(src, [geom_src], crop=True, filled=False,
                                  all_touched=False, indexes=1)
    data = np.asarray(clipped.data)
    valid = ~np.ma.getmaskarray(clipped) & np.isfinite(data)
    inside = geometry_mask([geom_src], out_shape=data.shape, transform=src_transform,
                           invert=True, all_touched=False)
    valid &= inside
    vals = data[valid].astype('float64')
    if not vals.size:
        raise ValueError('No valid DEM cells fall within Centre County')
    # Area-weight native geographic cells row-by-row; this is a pixel-center
    # rasterization estimate of covered county area, not exact vector coverage.
    geod = Geod(ellps='GRS80')
    row_areas = np.zeros(data.shape[0], dtype='float64')
    for r in range(data.shape[0]):
        y_n = src_transform.f + r * src_transform.e
        y_s = y_n + src_transform.e
        x_w = src_transform.c
        x_e = x_w + src_transform.a
        area, _ = geod.polygon_area_perimeter([x_w,x_e,x_e,x_w], [y_n,y_n,y_s,y_s])
        row_areas[r] = abs(area)
    cell_area_weights = np.broadcast_to(row_areas[:,None], data.shape)
    inside_area = float(cell_area_weights[inside].sum())
    valid_area = float(cell_area_weights[valid].sum())
    county_area, _ = geod.geometry_area_perimeter(county_area_geom)
    county_area = abs(float(county_area))
    pct = lambda q: float(np.percentile(vals, q))
    stats = {
        'valid_cell_count': int(vals.size),
        'inside_count': int(inside.sum()),
        'mean': float(vals.mean()), 'stddev_population': float(vals.std()),
        'minimum': float(vals.min()), 'p01': pct(1), 'p05': pct(5),
        'p25': pct(25), 'median': pct(50), 'p75': pct(75),
        'p95': pct(95), 'p99': pct(99), 'maximum': float(vals.max()),
        'county_area_km2_geodesic': county_area / 1e6,
        'rasterized_inside_area_km2_approx': inside_area / 1e6,
        'valid_area_km2_approx': valid_area / 1e6,
        'valid_area_to_county_area_ratio_pct_approx': 100 * valid_area / county_area,
        'valid_pct_rasterized_inside': 100 * valid.sum() / inside.sum(),
        'source_pixel_width_degrees': float(src.transform.a),
        'source_pixel_height_degrees': float(abs(src.transform.e)),
        'source_crs': src.crs.to_string(),
        'source_nodata': src.nodata,
        'source_dtype': src.dtypes[0],
        'source_vertical_units': src.units[0] if src.units else None,
        'source_scale': float(src.scales[0]), 'source_offset': float(src.offsets[0]),
        'source_tags': str(src.tags()),
        'inside_mask_method': 'native-grid pixel center inside county polygon; dataset nodata mask and finite values',
    }
    # Make display-only projected elevation surface. Bilinear interpolation is
    # explicitly not used for statistics. UTM 18N is appropriate to this local area.
    target_crs = 'EPSG:32618'
    selected_utm = selected.to_crs(target_crs)
    county_utm = selected_utm.geometry.iloc[0]
    xmin, ymin, xmax, ymax = county_utm.bounds
    pixel = 30.0
    xmin = math.floor(xmin/pixel)*pixel; ymin = math.floor(ymin/pixel)*pixel
    xmax = math.ceil(xmax/pixel)*pixel; ymax = math.ceil(ymax/pixel)*pixel
    width = int(round((xmax-xmin)/pixel)); height = int(round((ymax-ymin)/pixel))
    dst_transform = from_origin(xmin, ymax, pixel, pixel)
    display = np.full((height,width), np.nan, dtype='float32')
    warp_nodata = -9999.0
    source_for_warp = np.where(valid, data, warp_nodata).astype('float32')
    display_filled = np.full((height,width), warp_nodata, dtype='float32')
    reproject(source_for_warp, display_filled, src_transform=src_transform, src_crs=src.crs,
              src_nodata=warp_nodata, dst_transform=dst_transform, dst_crs=target_crs,
              dst_nodata=warp_nodata, resampling=Resampling.bilinear,
              init_dest_nodata=True)
    display = np.where(display_filled == warp_nodata, np.nan, display_filled)
    county_mask = rasterize([(mapping(county_utm),1)], out_shape=display.shape,
                            transform=dst_transform, fill=0, all_touched=False).astype(bool)
    display[~county_mask] = np.nan
    # Neighbor county borders are context only, not an elevation source.
    context_all = county_all[county_all['STATEFP'].astype(str).eq(str(selected.iloc[0]['STATEFP']))].to_crs(target_crs)
context = context_all[context_all.geometry.intersects(county_utm.buffer(30000))]

# CSV: one descriptive record. Null vertical units are explicitly rendered as unknown.
dem_hash = hashlib.sha256()
with open(DEM, 'rb') as source_file:
    for block in iter(lambda: source_file.read(8 * 1024 * 1024), b''):
        dem_hash.update(block)
versions = f'rasterio {rasterio.__version__}; GDAL {rasterio.__gdal_version__}; geopandas {gpd.__version__}; numpy {np.__version__}; pyproj {pyproj.__version__}; matplotlib {matplotlib.__version__}'
with open(CSV_OUT, 'w', newline='', encoding='utf-8') as f:
    fields = ['county','state','GEOID','source_sha256','software_versions','elevation_value_units','vertical_datum','surface_type',
              'source_acquisition_date','valid_cell_count','inside_cell_count',
              'valid_pct_rasterized_inside','county_area_km2_geodesic',
              'valid_area_km2_approx','valid_area_to_county_area_ratio_pct_approx',
              'mean','stddev_population','minimum','p01','p05','p25','median','p75','p95','p99','maximum',
              'source_crs','source_pixel_width_degrees','source_pixel_height_degrees',
              'source_dtype','source_nodata','source_scale','source_offset','statistics_sampling']
    row = {'county':'Centre','state':'Pennsylvania','GEOID':str(selected.iloc[0]['GEOID']),
           'source_sha256':dem_hash.hexdigest(),'software_versions':versions,
           'elevation_value_units':'undocumented source units','vertical_datum':'undocumented',
           'surface_type':'undocumented (bare-earth/DSM not established)',
           'source_acquisition_date':'undocumented',
           'valid_cell_count':stats['valid_cell_count'],'inside_cell_count':stats['inside_count'],
           'valid_pct_rasterized_inside':stats['valid_pct_rasterized_inside'],
           'county_area_km2_geodesic':stats['county_area_km2_geodesic'],
           'valid_area_km2_approx':stats['valid_area_km2_approx'],
           'valid_area_to_county_area_ratio_pct_approx':stats['valid_area_to_county_area_ratio_pct_approx'],
           'mean':stats['mean'],'stddev_population':stats['stddev_population'],
           'minimum':stats['minimum'],'p01':stats['p01'],'p05':stats['p05'],
           'p25':stats['p25'],'median':stats['median'],'p75':stats['p75'],
           'p95':stats['p95'],'p99':stats['p99'],'maximum':stats['maximum'],
           'source_crs':stats['source_crs'],
           'source_pixel_width_degrees':stats['source_pixel_width_degrees'],
           'source_pixel_height_degrees':stats['source_pixel_height_degrees'],
           'source_dtype':stats['source_dtype'],'source_nodata':stats['source_nodata'],
           'source_scale':stats['source_scale'],'source_offset':stats['source_offset'],
           'statistics_sampling':stats['inside_mask_method']}
    writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerow(row)

# Cartographic elevation-only map; no hillshade/slope is derived because z unit
# and scale are undocumented. Color ramp shows the supplied numeric values.
fig, ax = plt.subplots(figsize=(10,8), dpi=220)
img=ax.imshow(np.ma.masked_invalid(display), extent=(xmin,xmax,ymin,ymax), origin='upper',
              cmap='terrain', vmin=stats['p02'] if 'p02' in stats else pct(2),
              vmax=pct(98), interpolation='nearest', zorder=1)
context.boundary.plot(ax=ax, color='#555555', linewidth=0.45, alpha=0.65, zorder=3)
selected_utm.boundary.plot(ax=ax, color='#151515', linewidth=1.35, zorder=4)
cb=fig.colorbar(img, ax=ax, fraction=0.045, pad=0.035)
cb.set_label('Elevation raster value (source units undocumented)', fontsize=9)
ax.set_title('Centre County, Pennsylvania — elevation', fontsize=14, weight='bold', pad=12)
ax.text(0.015,0.015,
        f"Valid source cells: {stats['valid_cell_count']:,} ({stats['valid_pct_rasterized_inside']:.2f}% of rasterized county cells)\n"
        f"Coverage area ≈ {stats['valid_area_km2_approx']:,.1f} km²; values are not independently accuracy-checked",
        transform=ax.transAxes, fontsize=8, va='bottom', ha='left',
        bbox=dict(boxstyle='round,pad=0.35', facecolor='white', alpha=0.88, edgecolor='#777777'), zorder=5)
ax.set_xlabel('UTM zone 18N easting (km)'); ax.set_ylabel('UTM zone 18N northing (km)')
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f'{x/1000:.0f}'))
ax.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: f'{y/1000:.0f}'))
ax.set_xlim(xmin-12000, xmax+12000); ax.set_ylim(ymin-12000, ymax+12000)
ax.set_aspect('equal'); ax.grid(color='white', linewidth=.4, alpha=.45, zorder=2)
# North arrow
ax.annotate('N', xy=(0.95,0.91), xytext=(0.95,0.82), xycoords='axes fraction',
            ha='center', va='center', fontsize=10, weight='bold',
            arrowprops=dict(arrowstyle='-|>', color='black', lw=1.3), zorder=6)
# 10 km scale bar at lower right, in projected meters.
bar=10000.0; x0=xmin+0.72*(xmax-xmin); y0=ymin+0.06*(ymax-ymin)
ax.plot([x0,x0+bar],[y0,y0],color='black',linewidth=3,zorder=6)
ax.plot([x0,x0],[y0-400,y0+400],color='black',linewidth=1,zorder=6)
ax.plot([x0+bar,x0+bar],[y0-400,y0+400],color='black',linewidth=1,zorder=6)
ax.text(x0+bar/2,y0+900,'10 km',ha='center',va='bottom',fontsize=8,zorder=6,
        bbox=dict(facecolor='white',alpha=.75,edgecolor='none',pad=1))
fig.text(.5,.015,'Display reprojection: UTM 18N; bilinear resampling for visualization only. County boundary: supplied counties.geojson.',
         ha='center',fontsize=7,color='#444444')
fig.tight_layout(rect=(0,.035,1,1))
fig.savefig(PNG_OUT, bbox_inches='tight', facecolor='white')
plt.close(fig)

# QA gates and reproducibility checks.
assert stats['valid_cell_count'] == stats['inside_count']
assert abs(stats['valid_pct_rasterized_inside']-100) < 1e-9
assert np.isfinite(vals).all() and stats['minimum'] <= stats['median'] <= stats['maximum']
assert os.path.getsize(PNG_OUT)>10000 and os.path.getsize(CSV_OUT)>100
print('Wrote', PNG_OUT, CSV_OUT)
print('valid cells',stats['valid_cell_count'],'county area km2',round(stats['county_area_km2_geodesic'],3),
      'approx covered km2',round(stats['valid_area_km2_approx'],3),
      'coverage %',round(stats['valid_area_to_county_area_ratio_pct_approx'],5),
      'value range',round(stats['minimum'],3),round(stats['maximum'],3))
