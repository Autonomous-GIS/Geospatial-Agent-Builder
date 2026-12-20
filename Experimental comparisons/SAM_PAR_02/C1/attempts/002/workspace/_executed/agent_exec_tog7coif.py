import os, textwrap, rasterio, pandas as pd
out=os.environ['AGENT_WORKSPACE']
md='''# Harris County-area recorded hospital intensity and scale sensitivity

## Deliverables

- `harris_hospital_intensity.tif` — two-band Float32 GeoTIFF, one band per Gaussian KDE bandwidth (5 km, 15 km), intensity in recorded hospital records per km². Pixels outside the study area are NoData.
- `scale_sensitivity.csv` — one row per bandwidth, with summary intensity and cross-scale comparison metrics.

## Data and geographic scope

Inputs: `hospitals.csv` and `counties.geojson` from the supplied input directory. The study area is the union of Harris County, Texas (GEOID 48201), and the seven Texas counties whose polygon geometries intersect/share a boundary with Harris County: Brazoria, Chambers, Fort Bend, Galveston, Liberty, Montgomery, and Waller. The county union is the independent spatial mask; it is not derived from the event locations. Its projected area is approximately 20,868 km².

Hospital records were selected from Texas with nonmissing, numerically valid longitude/latitude and retained when their point is covered by the study-area county union (including boundary points). This yielded 149 location records: 134 marked OPEN and 15 marked CLOSED. Status was not used to exclude records: this is a map of recorded locations, not a verified current-operating-hospital inventory. Records were not deduplicated, and each record contributes equally; this is not bed-weighted or population-adjusted. Coordinates were transformed from EPSG:4326 to NAD83 / UTM zone 15N (EPSG:26915), suitable for local planar distances in metres.

## Method

A Gaussian kernel density estimate was computed for the 149 point records at two bandwidths, 5,000 m and 15,000 m. The raster grid has 1,000 m cells; cell values are evaluated at cell centers and expressed as **recorded hospital locations per km²**. The density estimate is normalized to integrate to one over the plane by the KDE algorithm, then multiplied by the number of records to give event intensity. Values outside the union of the eight counties are masked to NoData. The two scales are separate bands in the same projected GeoTIFF; the band descriptions and file tags identify units, CRS, and bandwidth.

The CSV reports, for each bandwidth, in-area mean, median, and maximum raster intensity; the 90th-percentile threshold and mean intensity among cells at or above that threshold; approximate integrated intensity within the county mask (the sum of cell-center KDE values times 1 km²); and the peak cell's projected and longitude/latitude coordinates. It also repeats cross-scale diagnostics: Pearson and Spearman correlation of in-mask cell values, Jaccard overlap between the scales' respective top-decile cells, and distance between their peak cells. The top-decile area is approximately 2,086 km² at this raster resolution.

## Scale comparison and interpretation

The 5 km bandwidth has a higher peak (0.1663 records/km²) than the 15 km bandwidth (0.03762 records/km²), as expected from less smoothing. The 15 km surface is more diffuse. Their in-mask raster values are positively associated (Pearson r = 0.771; Spearman rho = 0.802), but top-decile overlap is partial (Jaccard = 0.383). The peak cells are about 3.6 km apart, near (-95.398, 29.714) and (-95.429, 29.732), respectively. Thus the broad placement of high intensity is fairly similar, while the local footprint and peak magnitude are sensitive to bandwidth.

These are descriptive smoothed concentrations, not a test of statistically significant clustering. The estimate assumes equal contribution from each recorded point and does not account for population, beds, access, hospital service areas, reporting effort, or geocoding uncertainty. No edge correction is applied: KDE kernels are evaluated on the plane, then the raster is masked to the county union. Consequently, kernel mass outside the study area is omitted from in-mask summaries; the integrated raster value (146.1 records at 5 km; 141.4 at 15 km) is a raster approximation to in-window smoothed mass, not a corrected count. The 1 km cell grid and county mask also make these summaries approximate. The two bandwidths are a sensitivity comparison, not a confidence interval or inferential test.

## Reproducibility

The workflow uses every qualifying point record, a fixed county-based mask, EPSG:26915, 1 km cell size, and Gaussian bandwidths of 5 km and 15 km. Output values are deterministic for these inputs and parameters. No random simulation or inferential null model was used.
'''
path=os.path.join(out,'methods.md'); open(path,'w').write(md)
# validate outputs
with rasterio.open(os.path.join(out,'harris_hospital_intensity.tif')) as ds:
 print('tif',ds.count,ds.width,ds.height,ds.crs,ds.nodata,ds.descriptions)
 for i in [1,2]:
  a=ds.read(i,masked=True); print(i,'valid',a.count(),'range',float(a.min()),float(a.max()))
print('csv',pd.read_csv(os.path.join(out,'scale_sensitivity.csv')).shape)
print('methods bytes',os.path.getsize(path))
print('workspace artifacts',[(f,os.path.getsize(os.path.join(out,f))) for f in ['harris_hospital_intensity.tif','scale_sensitivity.csv','methods.md']])