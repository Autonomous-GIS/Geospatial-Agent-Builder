import os
ws=os.environ['AGENT_WORKSPACE']
script=r'''#!/usr/bin/env python3
"""Build a projected, county-masked Centre County elevation map and 1-km terrain table.
Inputs (read-only): counties.geojson and elevation_pa.tif in AGENT_DATA_DIR.
Outputs in AGENT_WORKSPACE: map.png, map_data.csv, decision_note.md.
"""
from pathlib import Path
import os, math
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.warp import reproject, Resampling, transform
from rasterio.features import geometry_mask
from affine import Affine
from shapely.geometry import box
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from matplotlib.ticker import FuncFormatter

DATA = Path(os.environ['AGENT_DATA_DIR'])
OUT = Path(os.environ['AGENT_WORKSPACE'])
COUNTIES = DATA / 'counties.geojson'
DEM = DATA / 'elevation_pa.tif'
TARGET_CRS = 'EPSG:26918'  # NAD83 / UTM zone 18N, linear metres
PIXEL_M = 30.0
GRID_M = 1000.0

def main():
    counties = gpd.read_file(COUNTIES)
    hit = counties.loc[counties['GEOID'].astype(str) == '42027']
    if len(hit) != 1:
        raise ValueError(f'Expected one Centre County GEOID 42027; found {len(hit)}')
    county = hit.to_crs(TARGET_CRS).geometry.iloc[0]
    minx, miny, maxx, maxy = county.bounds
    xmin, ymin = math.floor(minx/PIXEL_M)*PIXEL_M, math.floor(miny/PIXEL_M)*PIXEL_M
    xmax, ymax = math.ceil(maxx/PIXEL_M)*PIXEL_M, math.ceil(maxy/PIXEL_M)*PIXEL_M
    width, height = int(round((xmax-xmin)/PIXEL_M)), int(round((ymax-ymin)/PIXEL_M))
    dst_transform = Affine(PIXEL_M, 0, xmin, 0, -PIXEL_M, ymax)
    elev = np.full((height, width), np.nan, dtype=np.float32)
    with rasterio.open(DEM) as src:
        src_crs, nodata = src.crs, src.nodata
        native_res, dem_bounds = src.res, src.bounds
        reproject(source=rasterio.band(src, 1), destination=elev,
                  src_transform=src.transform, src_crs=src.crs, src_nodata=nodata,
                  dst_transform=dst_transform, dst_crs=TARGET_CRS,
                  dst_nodata=np.nan, resampling=Resampling.bilinear,
                  init_dest_nodata=True)
    inside = geometry_mask([county.__geo_interface__], out_shape=elev.shape,
                           transform=dst_transform, invert=True, all_touched=False)
    valid = inside & np.isfinite(elev)
    if valid.sum() == 0:
        raise ValueError('No valid DEM pixels inside county boundary')
    z = elev[valid].astype(np.float64)
    # Geographic coordinates of raster-cell centers are derived from the projected grid.
    rr, cc = np.where(valid)
    east = xmin + (cc + .5)*PIXEL_M
    north = ymax - (rr + .5)*PIXEL_M
    gx = np.floor(east/GRID_M).astype(np.int64)
    gy = np.floor(north/GRID_M).astype(np.int64)
    df = pd.DataFrame({'gx':gx, 'gy':gy, 'z':z})
    grouped = df.groupby(['gx','gy'], sort=True).z.agg(sample_count='count',
               mean_elevation_m='mean', min_elevation_m='min', max_elevation_m='max',
               std_elevation_m='std').reset_index()
    # Store exact county area represented in each 1-km lattice square; terrain summaries
    # use valid 30-m cell centers that fall within the county polygon.
    areas=[]
    for row in grouped.itertuples(index=False):
        cell=box(row.gx*GRID_M,row.gy*GRID_M,(row.gx+1)*GRID_M,(row.gy+1)*GRID_M)
        areas.append(county.intersection(cell).area/1e6)
    grouped['county_area_km2'] = areas
    cx=(grouped.gx.to_numpy()+.5)*GRID_M
    cy=(grouped.gy.to_numpy()+.5)*GRID_M
    lon,lat=transform(TARGET_CRS,'EPSG:4326',cx.tolist(),cy.tolist())
    grouped['center_lon']=lon; grouped['center_lat']=lat
    grouped=grouped[['center_lon','center_lat','county_area_km2','sample_count',
                     'mean_elevation_m','min_elevation_m','max_elevation_m','std_elevation_m']]
    grouped.to_csv(OUT/'map_data.csv', index=False, float_format='%.4f')

    # Terrain visualization: colored elevation with hillshade. All rasterized outside pixels transparent.
    show=np.where(valid,elev,np.nan)
    fill=np.where(np.isfinite(show),show,float(np.nanmean(z)))
    shade=LightSource(azdeg=315,altdeg=42).hillshade(fill, vert_exag=1.0, dx=PIXEL_M, dy=PIXEL_M)
    cmap=plt.get_cmap('terrain')
    norm=plt.Normalize(vmin=float(np.percentile(z,1)),vmax=float(np.percentile(z,99)))
    rgb=LightSource(azdeg=315,altdeg=42).shade(fill,cmap=cmap,norm=norm,
         vert_exag=1.0,dx=PIXEL_M,dy=PIXEL_M,fraction=1.0)
    rgba=np.dstack([rgb[:,:,:3], valid.astype(float)])
    extent=(xmin,xmax,ymin,ymax)
    fig,ax=plt.subplots(figsize=(10,9), constrained_layout=True)
    ax.imshow(rgba,extent=extent,origin='upper',interpolation='nearest')
    bx,by=county.exterior.xy
    ax.plot(bx,by,color='#242424',linewidth=1.4,zorder=4)
    # Compact 10 km scale bar and north arrow in projected coordinates.
    sx=xmin+0.055*(xmax-xmin); sy=ymin+0.055*(ymax-ymin)
    ax.plot([sx,sx+10000],[sy,sy],color='black',linewidth=4,solid_capstyle='butt',zorder=6)
    ax.plot([sx,sx+10000],[sy,sy],color='white',linewidth=2,solid_capstyle='butt',zorder=7)
    ax.text(sx+5000,sy+1400,'10 km',ha='center',va='bottom',fontsize=9,
            bbox=dict(facecolor='white',alpha=.8,edgecolor='none',pad=1),zorder=8)
    nx=xmax-0.08*(xmax-xmin); ny=ymax-0.08*(ymax-ymin)
    ax.annotate('N',xy=(nx,ny),xytext=(nx,ny-9000),ha='center',va='center',
                fontsize=12,fontweight='bold',arrowprops=dict(arrowstyle='-|>',lw=1.4,color='black'),zorder=8)
    # Colorbar based on the elevation color ramp.
    sm=plt.cm.ScalarMappable(norm=norm,cmap=cmap); sm.set_array([])
    cb=fig.colorbar(sm,ax=ax,shrink=.68,pad=.025); cb.set_label('Elevation (m; raster units not tagged)')
    ax.set_aspect('equal'); ax.set_xlim(xmin,xmax); ax.set_ylim(ymin,ymax)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:f'{v/1000:.0f}'))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:f'{v/1000:.0f}'))
    ax.set_xlabel('Easting (km, UTM zone 18N)'); ax.set_ylabel('Northing (km, UTM zone 18N)')
    ax.set_title('Centre County, Pennsylvania — Elevation\n30 m projected grid; county boundary defines coverage',fontsize=14,pad=12)
    ax.text(.01,.01,'DEM input: elevation_pa.tif; bilinear reprojection. Shading emphasizes relief.',
            transform=ax.transAxes,fontsize=8,color='#222',bbox=dict(facecolor='white',alpha=.78,edgecolor='none',pad=3))
    fig.savefig(OUT/'map.png',dpi=220,bbox_inches='tight',facecolor='white')
    plt.close(fig)

    area=county.area/1e6
    stats={'valid_pixels':int(valid.sum()),'coverage_pct':float(100*valid.sum()/inside.sum()),
           'area_km2':float(area),'min':float(np.min(z)),'max':float(np.max(z)),
           'mean':float(np.mean(z)),'median':float(np.median(z)),
           'p10':float(np.percentile(z,10)),'p90':float(np.percentile(z,90)),
           'std':float(np.std(z)),'relief':float(np.max(z)-np.min(z)),
           'source_crs':str(src_crs),'native_res':native_res,'dem_bounds':dem_bounds,
           'county_bounds':county.bounds,'grid_rows':len(grouped),'target_shape':elev.shape}
    # Automated quality checks: geometry coverage, CSV consistency, finite/in-range outputs.
    assert stats['coverage_pct'] >= 99.0, f"DEM valid coverage only {stats['coverage_pct']:.2f}%"
    assert np.isfinite(z).all() and stats['min'] > 0 and stats['max'] < 3000
    assert len(grouped)>0 and grouped.sample_count.sum()==valid.sum()
    check=pd.read_csv(OUT/'map_data.csv')
    assert len(check)==len(grouped) and int(check.sample_count.sum())==valid.sum()
    assert (check.county_area_km2>0).all()
    note=f'''# Centre County elevation map — decision note

## Method and coverage
Used county GEOID **42027** from `counties.geojson` as the authoritative map boundary. The elevation source is `elevation_pa.tif` (NAD83; native cell spacing {native_res[0]:.8f}° × {native_res[1]:.8f}°; nodata {nodata:g}). Reprojected with bilinear resampling to a 30 m grid in NAD83 / UTM zone 18N (EPSG:26918), then retained pixel centers inside the county polygon. County boundary area is **{area:.1f} km²**; **{valid.sum():,}** valid raster cells cover **{stats['coverage_pct']:.3f}%** of the county rasterized area. The map displays only county coverage; it is not a statewide mosaic.

## Terrain summary
Elevation values span **{stats['min']:.1f}–{stats['max']:.1f}**, with mean **{stats['mean']:.1f}**, median **{stats['median']:.1f}**, and 10th–90th percentile **{stats['p10']:.1f}–{stats['p90']:.1f}**. Relief (max–min) is **{stats['relief']:.1f}**. These values are interpreted as metres because the input raster has no explicit band-unit tag; that interpretation should be checked against the DEM's upstream metadata before high-stakes use. They are raster-derived estimates, not surveyed elevations.

`map_data.csv` summarizes valid 30 m cell centers by intersecting 1 km UTM grid square (mean/min/max/standard deviation and sample count); county area per row is the exact polygon–square intersection. `map.png` shows elevation tint with hillshade; the color scale clips display colors at the 1st/99th percentiles, without clipping the CSV or summary statistics.

## Validation
The build checked county selection uniqueness, nonempty/in-range elevation values, >=99% rasterized coverage, CSV sample-count reconciliation, and positive cell-intersection areas. Passed: {stats['coverage_pct']:.3f}% valid coverage; CSV count = {valid.sum():,} cells across {len(grouped):,} 1 km squares. Re-run `analysis.py` to regenerate all deliverables from the supplied inputs.
'''
    (OUT/'decision_note.md').write_text(note)
    print('STATS',stats)
    print('OUTPUTS',[(p.name,p.stat().st_size) for p in [OUT/'map.png',OUT/'map_data.csv',OUT/'decision_note.md']])

if __name__=='__main__': main()
'''
open(os.path.join(ws,'analysis.py'),'w').write(script)
print('wrote',len(script))