import os,json,math,csv
from pathlib import Path
import numpy as np,rasterio
from rasterio.warp import reproject,Resampling,transform_geom
from rasterio.windows import from_bounds,Window
from rasterio.features import geometry_mask
from shapely.geometry import shape,mapping
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(exist_ok=True)
feature=next(f for f in json.load(open(root/'counties.geojson'))['features'] if f['properties'].get('GEOID')=='53033')
with rasterio.open(root/'landcover_wa.tif') as lc, rasterio.open(root/'elevation_wa.tif') as dem:
    county_geom=shape(feature['geometry'])
    g5070=transform_geom('EPSG:4326',lc.crs,mapping(county_geom),precision=8)
    b=from_bounds(*shape(g5070).bounds,transform=lc.transform)
    r0,c0=math.floor(b.row_off),math.floor(b.col_off); r1,c1=math.ceil(b.row_off+b.height),math.ceil(b.col_off+b.width)
    core=Window(c0,r0,c1-c0,r1-r0); ext=Window(c0-1,r0-1,c1-c0+2,r1-r0+2)
    cover=lc.read(1,window=core); transform=lc.window_transform(core)
    in_county=geometry_mask([g5070],out_shape=cover.shape,transform=transform,invert=True,all_touched=False)
    elev=np.full((int(ext.height),int(ext.width)),np.nan,np.float32)
    reproject(rasterio.band(dem,1),elev,src_transform=dem.transform,src_crs=dem.crs,src_nodata=dem.nodata,dst_transform=lc.window_transform(ext),dst_crs=lc.crs,dst_nodata=np.nan,resampling=Resampling.bilinear)
    z=elev
    dx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/240.0
    dy=((z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:])-(z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:]))/240.0
    neighbors=np.ones((z.shape[0]-2,z.shape[1]-2),dtype=bool)
    for rr in range(3):
      for cc in range(3): neighbors &= np.isfinite(z[rr:rr+neighbors.shape[0],cc:cc+neighbors.shape[1]])
    slope=np.degrees(np.arctan(np.hypot(dx,dy)))
    valid_codes=[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95]
    valid=in_county & np.isin(cover,valid_codes) & neighbors & np.isfinite(slope)
    forest=np.isin(cover,[41,42,43]); group_masks=[('Forested (classes 41–43)',forest),('Other valid land cover',~forest),('All valid land cover',np.ones(cover.shape,dtype=bool))]
    metrics=[]
    for group, gm in group_masks:
      a=slope[valid&gm].astype(np.float64)
      row={'cover_group':group,'pixel_count':int(a.size),'area_km2':a.size*0.0009,'share_of_valid_area_pct':100*a.size/int(valid.sum()),'mean_slope_deg':float(a.mean()),'median_slope_deg':float(np.median(a)),'p90_slope_deg':float(np.percentile(a,90)),'p95_slope_deg':float(np.percentile(a,95)),'slope_lt5_pct':100*np.mean(a<5),'slope_5_to_lt15_pct':100*np.mean((a>=5)&(a<15)),'slope_15_to_lt30_pct':100*np.mean((a>=15)&(a<30)),'slope_ge30_pct':100*np.mean(a>=30)}
      metrics.append(row)
    print(metrics)
    # write deliverable CSV
    csvpath=ws/'king_terrain_cover.csv'
    with open(csvpath,'w',newline='') as fp:
      writer=csv.DictWriter(fp,fieldnames=metrics[0].keys());writer.writeheader()
      for row in metrics: writer.writerow({k:(f'{v:.4f}' if isinstance(v,float) else v) for k,v in row.items()})
    total, frow, orow=metrics[2],metrics[0],metrics[1]
    # provenance and geometry context
    county_area_km2=county_geom.area
    print('geo bounds lonlat',county_geom.bounds,'geom degree2',county_area_km2)
    diff=frow['mean_slope_deg']-orow['mean_slope_deg']
    summary=f'''# King County terrain steepness by 2024 land cover

## Geographic scope

The analysis covers **King County, Washington (GEOID 53033)**, using the King County feature in the supplied `counties.geojson`. The county extends approximately from **47.087° to 47.780° N** and **122.538° to 121.068° W**, from the Puget Sound lowlands west of the Cascade crest into the mountainous eastern county. Raster cells were assigned to the county by a pixel-center-in-polygon rule. The reported pixel area includes mapped water and other nonforest classes; it is not a measure of land-only area.

## Results

Across **{total['pixel_count']:,}** valid 30 m cells ({total['area_km2']:,.1f} km²), cells mapped as forest classes **41, 42, and 43** (deciduous, evergreen, mixed forest) have a mean terrain slope of **{frow['mean_slope_deg']:.2f}°**, versus **{orow['mean_slope_deg']:.2f}°** for all other valid land-cover classes. The forested-minus-other mean difference is **{diff:.2f}°**. Median slope is **{frow['median_slope_deg']:.2f}°** in forest and **{orow['median_slope_deg']:.2f}°** elsewhere; the 90th percentiles are **{frow['p90_slope_deg']:.2f}°** and **{orow['p90_slope_deg']:.2f}°**, respectively.

A slope of at least 15° occurs in **{100-frow['slope_lt5_pct']-frow['slope_5_to_lt15_pct']:.1f}%** of forest cells and **{100-orow['slope_lt5_pct']-orow['slope_5_to_lt15_pct']:.1f}%** of other cells. At least 30°: **{frow['slope_ge30_pct']:.1f}%** of forest and **{orow['slope_ge30_pct']:.1f}%** of other cells. Forest cells comprise **{frow['share_of_valid_area_pct']:.1f}%** of valid analyzed area.

This is a descriptive spatial comparison, not evidence that forest cover causes steeper terrain. Land cover and terrain co-vary geographically: the eastern mountainous part of the county has more forest and steeper relief, while developed lowlands and water are concentrated farther west. The overall class-group contrast therefore reflects both terrain and where each cover type occurs.

## Reading the CSV

`king_terrain_cover.csv` reports summary rows for forest, other classes, and all valid cells. Area is pixel count × 900 m²; slope distribution columns are percentages within each row. Slope bins use degrees: <5, 5–<15, 15–<30, and ≥30. “Other” includes water, wetlands, developed, and all other valid mapped classes. Woody wetlands (class 90) are not included in the strict forest grouping.
'''
    (ws/'geographic_summary.md').write_text(summary)
    methods=f'''# Methods: King County terrain–land-cover comparison

## Inputs and interpretation

- `counties.geojson`: county boundaries and attributes; selected King County by `GEOID = 53033` (coordinates treated as geographic WGS 84 for reprojection).
- `landcover_wa.tif`: categorical 30 m raster in EPSG:5070, with integer class values consistent with NLCD-style land-cover codes and 0 as nodata.
- `elevation_wa.tif`: elevation raster in EPSG:4269 at 1 arc-second spacing, float elevation values with -9999 nodata. Raster metadata do not include a source citation or land-cover year; the 2024 designation is taken from the task/input context, not independently verified from embedded tags.

Forest is defined narrowly as land-cover classes **41, 42, 43** (deciduous, evergreen, and mixed forest). Every other valid class is grouped as “Other,” including class 90 (woody wetlands). Valid land-cover values used: 11, 12, 21, 22, 23, 24, 31, 41, 42, 43, 52, 71, 81, 82, 90, 95. Value 0 and any other values are excluded.

## Processing

1. Reproject the King County boundary from geographic coordinates to the land-cover raster CRS (EPSG:5070). Select land-cover pixels whose centers fall inside the county polygon (`all_touched=False`). The analysis uses the land-cover raster’s native 30 m equal-area grid.
2. Reproject elevation onto the aligned 30 m land-cover grid for the county bounding window, using bilinear resampling and retaining a one-cell buffer around the analytical window. Elevation and horizontal coordinates are in metres.
3. Calculate slope in degrees using Horn’s 3×3 finite-difference estimator. For cell size \(d=30\) m, the east–west and north–south derivatives are the weighted opposing-neighbor differences divided by \(8d\); slope is \(\arctan(\sqrt{(dz/dx)^2+(dz/dy)^2})\), converted to degrees. Cells without a complete 3×3 valid elevation neighborhood are excluded.
4. Retain only in-county pixels with a valid land-cover code and valid derived slope. Summarize slope separately for forest classes, all other valid classes, and the full valid sample. Pixel areas are counted as 900 m² each; area statistics are descriptive raster-cell areas.

## CSV fields

`king_terrain_cover.csv` contains pixel count, estimated area, share of valid analyzed area, mean/median/90th/95th percentile slope, and within-group percentage in four slope bins (<5°, 5–<15°, 15–<30°, ≥30°). Percentages are based on pixel counts. Rounded values are provided to four decimal places.

## Limitations

Slope estimates depend on resampling the 1-arc-second elevation data to 30 m before applying the neighborhood operator; they are not a terrain model at the original DEM resolution. Forest/nonforest contrasts are observational and spatially confounded by the east–west elevation/urbanization gradient. No weighting by land-cover confidence or subpixel cover was possible. Input raster metadata lack authoritative product/year provenance, so the “2024” label follows the supplied task context. Boundary-edge handling follows pixel-center inclusion, and mapped water is included in “Other.”
'''
    (ws/'methods.md').write_text(methods)
    print('Wrote',csvpath,ws/'geographic_summary.md',ws/'methods.md')