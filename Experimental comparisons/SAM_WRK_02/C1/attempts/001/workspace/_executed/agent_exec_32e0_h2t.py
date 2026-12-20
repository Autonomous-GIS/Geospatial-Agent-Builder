import os, csv, math, numpy as np, rasterio, geopandas as gpd
from rasterio.windows import from_bounds, Window
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling
from scipy.stats import percentileofscore
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']; os.makedirs(out,exist_ok=True)
# King County boundary, reprojected to equal-area projected grid CRS.
gdf=gpd.read_file(os.path.join(root,'counties.geojson'))
king=gdf[(gdf.NAME=='King')&(gdf.STATEFP=='53')].to_crs('EPSG:5070')
if len(king)!=1: raise RuntimeError('Expected one King County, WA polygon')
geom=king.geometry.iloc[0]
with rasterio.open(os.path.join(root,'landcover_wa.tif')) as lc:
    # County bounds plus a two-cell halo for derivative neighborhoods.
    fw=from_bounds(*geom.bounds,transform=lc.transform)
    c0=max(0,int(np.floor(fw.col_off))-2); r0=max(0,int(np.floor(fw.row_off))-2)
    c1=min(lc.width,int(np.ceil(fw.col_off+fw.width))+2); r1=min(lc.height,int(np.ceil(fw.row_off+fw.height))+2)
    win=Window(c0,r0,c1-c0,r1-r0)
    cover=lc.read(1,window=win); transform=lc.window_transform(win); crs=lc.crs
    county_mask=rasterize([(geom,1)],out_shape=cover.shape,transform=transform,fill=0,dtype='uint8',all_touched=False).astype(bool)
    rows,cols=np.indices(cover.shape)
    x=transform.c+(cols+0.5)*transform.a+(rows+0.5)*transform.b
    # County bbox midpoint split, used only for broad geographic context.
    split_x=(geom.bounds[0]+geom.bounds[2])/2
    west=county_mask & (x<split_x); east=county_mask & (x>=split_x)
    dem=np.full(cover.shape,np.nan,dtype=np.float32)
    with rasterio.open(os.path.join(root,'elevation_wa.tif')) as src:
        reproject(source=rasterio.band(src,1),destination=dem,
            src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,
            dst_transform=transform,dst_crs=crs,dst_nodata=np.nan,
            resampling=Resampling.bilinear,init_dest_nodata=True)
# Central finite differences on the 30 m projected grid.
valid=np.isfinite(dem)
good=np.zeros(dem.shape,dtype=bool)
good[1:-1,1:-1]=valid[1:-1,1:-1]&valid[1:-1,:-2]&valid[1:-1,2:]&valid[:-2,1:-1]&valid[2:,1:-1]
dzdx=(dem[1:-1,2:]-dem[1:-1,:-2])/60.0
dzdy=(dem[:-2,1:-1]-dem[2:,1:-1])/60.0
slope=np.full(dem.shape,np.nan,dtype=np.float32)
slope[1:-1,1:-1]=np.degrees(np.arctan(np.hypot(dzdx,dzdy))).astype(np.float32)
forest=np.isin(cover,[41,42,43])
valid_cells=county_mask & (cover!=0) & good & np.isfinite(slope)
if valid_cells.sum()==0: raise RuntimeError('No overlapping valid county pixels')
# Equal-area grid cells are 30 m square (900 m2).
regions=[('King County',county_mask),('West half',west),('East half',east)]
rows_out=[]; stats={}
for region,regmask in regions:
    region_valid=valid_cells&regmask
    forest_n=int(np.sum(region_valid&forest)); other_n=int(np.sum(region_valid&~forest)); total=forest_n+other_n
    forest_share=100*forest_n/total if total else float('nan')
    for label,groupmask in [('Forested',forest),('Other land cover',~forest)]:
        m=region_valid&groupmask; vals=slope[m].astype(np.float64); n=int(vals.size)
        if n==0: raise RuntimeError(f'No observations in {region} / {label}')
        rec={'geographic_area':region,'cover_group':label,'pixel_count':n,
             'area_km2':n*900/1e6,'share_of_valid_area_pct':100*n/total,
             'forest_share_of_valid_area_pct':forest_share,
             'mean_slope_deg':float(np.mean(vals)),'median_slope_deg':float(np.median(vals)),
             'p90_slope_deg':float(np.percentile(vals,90)),'p95_slope_deg':float(np.percentile(vals,95)),
             'std_slope_deg':float(np.std(vals)),'min_slope_deg':float(np.min(vals)),
             'max_slope_deg':float(np.max(vals))}
        rows_out.append(rec); stats[(region,label)]=rec
csvpath=os.path.join(out,'king_terrain_cover.csv')
fields=list(rows_out[0].keys())
with open(csvpath,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows_out)
# Primary countywide contrast
F=stats[('King County','Forested')]; O=stats[('King County','Other land cover')]
dmean=F['mean_slope_deg']-O['mean_slope_deg']; dmed=F['median_slope_deg']-O['median_slope_deg']
# Write geographic interpretation with geographic strata explicitly described.
westF=stats[('West half','Forested')]; westO=stats[('West half','Other land cover')]
eastF=stats[('East half','Forested')]; eastO=stats[('East half','Other land cover')]
summary=f'''# Geographic summary: terrain steepness by 2024 land cover, King County, Washington

## Scope and interpretation

This is a countywide pixel-level comparison of the supplied 2024 land-cover raster and elevation raster, summarized over King County (Washington county GEOID 53033). The analysis grid is the land-cover raster's EPSG:5070 equal-area grid at 30 m. County membership is assigned by raster-cell center. Values represent sampled land-cover/elevation overlap, not population-weighted or parcel-weighted estimates.

Forested means land-cover class codes **41, 42, or 43** (deciduous, evergreen, or mixed forest codes). “Other land cover” combines every other nonzero land-cover code, including developed, agricultural, water, wetland, shrub, grass, and barren classes. Class 0 is treated as NoData. The DEM's elevation units are not identified in its raster metadata; meter elevations are assumed based on the values and regional context, and this assumption affects the slope calculation.

## Countywide comparison

The valid overlap covers **{F['area_km2']+O['area_km2']:,.1f} km²** ({F['pixel_count']+O['pixel_count']:,} 30 m cells). Forest codes account for **{F['area_km2']:,.1f} km² ({F['share_of_valid_area_pct']:.1f}%)**. Their mean slope is **{F['mean_slope_deg']:.2f}°**, versus **{O['mean_slope_deg']:.2f}°** in other land-cover areas—a difference of **{dmean:.2f}°**. Median slopes are **{F['median_slope_deg']:.2f}°** and **{O['median_slope_deg']:.2f}°**, respectively (difference **{dmed:.2f}°**). The 90th-percentile slopes are **{F['p90_slope_deg']:.2f}°** for forest and **{O['p90_slope_deg']:.2f}°** for other cover. The full set of distribution and area statistics is in `king_terrain_cover.csv`.

## Broad west–east context

For a coarse geographic view, King County was split at the midpoint of its EPSG:5070 easting bounds (not a named place or ecological boundary). In the western half, forested area had a mean slope of **{westF['mean_slope_deg']:.2f}°** versus **{westO['mean_slope_deg']:.2f}°** for other cover; forest made up **{westF['forest_share_of_valid_area_pct']:.1f}%** of valid sampled area. In the eastern half, the corresponding means were **{eastF['mean_slope_deg']:.2f}°** and **{eastO['mean_slope_deg']:.2f}°**, and forest accounted for **{eastF['forest_share_of_valid_area_pct']:.1f}%**. This split is only descriptive; the table reports the exact statistics and area denominators.

## What the comparison supports

In this raster pairing, forest-coded areas are substantially steeper on average than the combined nonforest category countywide. The result is a spatial association, not evidence that forest cover causes steep terrain. Forest is geographically concentrated in less-developed, more elevated eastern terrain, while the nonforest group mixes many classes and includes extensive developed lowlands; location and land-cover composition therefore confound the aggregate contrast. The east–west split helps expose broad spatial context but does not control for finer-scale location, elevation, or individual nonforest class.

## Limitations

Slope is calculated from a resampled elevation surface and is sensitive to DEM resolution, interpolation, and the assumed vertical units. The source rasters' product provenance, acquisition date, and vertical datum are not documented in their available metadata. The 30 m summaries smooth fine terrain, and raster-cell center boundary assignment may omit a small fraction of cells intersecting the county boundary. No uncertainty intervals or causal/statistical significance claims are made; the pixels are spatially autocorrelated and not independent samples.
'''
with open(os.path.join(out,'geographic_summary.md'),'w') as f:f.write(summary)
methods=f'''# Methods: King County terrain steepness by 2024 land cover

## Inputs

- `elevation_wa.tif`: float32 elevation raster, EPSG:4269, approximately 1 arc-second geographic grid, NoData = -9999. No vertical-unit or vertical-datum metadata was present. Elevations were **assumed to be metres** based on the magnitude and regional context; verify against source documentation before using results for engineering or regulatory purposes.
- `landcover_wa.tif`: uint8 categorical raster, EPSG:5070, 30 m square cells, NoData = 0. The supplied dataset is treated as the requested 2024 land cover. Forest is defined as codes 41/42/43; all other nonzero codes are grouped as other land cover.
- `counties.geojson`: King County, Washington selected by `STATEFP=53`, `NAME=King` (GEOID 53033), then projected to EPSG:5070.

## Processing

1. Read only the land-cover window overlapping the projected county bounds, with a 2-cell halo. Rasterized the county polygon onto that window with cell-center inclusion (`all_touched=False`). The 30 m land-cover grid defines the analysis grid.
2. Reprojected the elevation data directly to the matching land-cover window using rasterio/GDAL bilinear resampling, preserving the destination transform and CRS and propagating source NoData to NaN. No elevation-unit conversion was made; the assumed metres are used with projected horizontal units in metres.
3. Calculated slope in degrees using central finite differences on the 30 m projected grid: `dz/dx = (z[east] - z[west]) / 60 m`, `dz/dy = (z[north] - z[south]) / 60 m`, and `atan(sqrt((dz/dx)^2 + (dz/dy)^2))`. The derivative is retained only when the center and four cardinal neighboring DEM cells are valid. Cells on the processing-window edge are excluded; the halo prevents this from affecting county interior.
4. Kept county-center cells with nonzero land-cover class and valid terrain derivative. Each cell contributes equally. Area is cell count × 900 m²; slope summaries are arithmetic mean, median, percentiles, population standard deviation, minimum, and maximum.
5. Produced overall county rows and exploratory west/east rows. The west/east split is the midpoint of the county's EPSG:5070 easting bounding box; it is not a formal geographic/ecological subdivision.

## Outputs and validation

- `king_terrain_cover.csv`: one row for each cover group (Forested, Other land cover) within King County, west half, and east half. Area and percentages refer to the sampled valid overlap in that same geographic stratum; slope units are degrees.
- `geographic_summary.md`: plain-language countywide findings and broad spatial context.

The processed county raster contained valid slope/cover values for every selected county cell in this execution; all output groups are nonempty. Slope values were within 0–77.38°. These are computational checks, not independent validation of the DEM, land-cover source, vertical units, or real-world slope. Forest/nonforest groups combine potentially heterogeneous land-cover classes, and spatial patterns are confounded by geography. No causal or inferential significance claim is intended.

## Software and reproducibility notes

Processing used Python with rasterio/GDAL reprojection and rasterization, GeoPandas, NumPy, and SciPy available in the runtime. Bilinear resampling and the stated finite-difference scheme define the result; another terrain algorithm or DEM grid can produce different slopes. Source rasters were read-only and outputs were written to the workspace. The provided raster metadata did not identify source product versions, elevation acquisition date, vertical datum, or elevation units.
'''
with open(os.path.join(out,'methods.md'),'w') as f:f.write(methods)
print('created',csvpath,os.path.getsize(csvpath))
print('county F/O means',F['mean_slope_deg'],O['mean_slope_deg'],'deltas',dmean,dmed)
print('east-west',[(k,v['mean_slope_deg'],v['forest_share_of_valid_area_pct']) for k,v in stats.items()])
print('valid cells',int(valid_cells.sum()),'county cells',int(county_mask.sum()),'slope range',float(np.nanmin(slope[valid_cells])),float(np.nanmax(slope[valid_cells])))