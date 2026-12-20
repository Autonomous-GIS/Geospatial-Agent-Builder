import os, json, rasterio, numpy as np
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'joint_coverage.tif')
with rasterio.open(p) as d:
 a=d.read(1); vals,counts=np.unique(a,return_counts=True)
 print('raster',d.crs,d.transform,d.width,d.height,d.nodata,'unique/counts',dict(zip(vals.tolist(),counts.tolist())),'bounds',d.bounds)
# write narrative
md='''# Fitness for use: joint elevation and land-cover coverage in Coconino County

## Finding

On a common 30 m grid, **48,311.019 km²** of the county is represented by valid pixels in **both** supplied rasters. This is **99.9856%** of the county pixels selected by the stated pixel-center rasterization rule. The estimated uncovered portion is **6.9795 km²** (7,755 target-grid pixels). The projected county polygon area is **48,317.984 km²**; the small difference between this and the rasterized denominator is a boundary/pixelization effect.

This is a **valid-data coverage** result, not just overlap of raster bounding boxes. “Valid” means the source band mask permits the pixel and, for floating point values, the value is finite. No product-specific QA filtering was possible or applied.

## Method and deliverables

- AOI: `counties.geojson`, feature GEOID `04005` (Coconino County, Arizona); geometry was valid.
- Common assessment grid: native land-cover grid, **EPSG:5070**, 30 m × 30 m, an equal-area projection. Area estimates use 900 m² per target pixel.
- AOI inclusion: pixel center inside polygon (`all_touched=False`), applied consistently to numerator and denominator.
- Elevation validity mask was warped to the land-cover grid using nearest-neighbor resampling. Raster values themselves were not resampled. Joint coverage is the logical AND of the two validity masks within the AOI.
- `joint_coverage.tif`: 1 = both inputs valid; 0 = inside the rasterized AOI but not jointly valid; 255 = outside AOI (NoData). The raster is cropped to the land-cover-grid window around the county.
- `coconino_joint_coverage.json`: machine-readable inputs, method, counts, areas, fractions, output interpretation, and limitations.

## Fitness assessment

**For analyses requiring only spatial co-coverage, the inputs are nearly complete and the joint coverage layer is suitable as a spatial inclusion mask.** Almost all county pixels are supported by both data sources. The joint fraction is 0.9998556; coverage should not be described as literally complete.

The binary mask does **not** establish that either dataset is scientifically appropriate for a particular analysis. Before use, check the elevation vertical datum/units, acquisition or compilation dates, land-cover class definitions and legend, and any source-specific quality flags. Land-cover class 0 is excluded because the raster metadata declares 0 as NoData. If zero is actually a meaningful class in this product, the resulting coverage would be understated and its validity semantics must be revisited. The elevation source has 1-arc-second cells while land cover is 30 m; nearest-neighbor mask reprojection is a practical co-registration rule, not an exact calculation of shared source-pixel footprints. County-edge areas and the reported areas are pixel-count estimates, not exact polygon–pixel intersections.

For analyses sensitive to small gaps, boundary precision, cloud/quality exclusions, or time alignment, inspect `joint_coverage.tif` and apply documented product QA rules before treating the pixels as usable observations. No suitability claim about elevation values or land-cover thematic accuracy is implied by this assessment.

## Coverage counts

| Quantity | Result |
|---|---:|
| Rasterized county pixels | 53,686,665 |
| Land-cover valid pixels in AOI | 53,679,359 |
| Elevation valid pixels after warp in AOI | 53,679,438 |
| Jointly valid pixels in AOI | 53,678,910 |
| Joint coverage area estimate | 48,311.019 km² |
| Joint fraction of rasterized AOI pixels | 99.9856% |
| Not jointly covered area estimate | 6.9795 km² |
'''
with open(os.path.join(w,'fitness_for_use.md'),'w') as f:f.write(md)
# Validate deliverables and counts
with open(os.path.join(w,'coconino_joint_coverage.json')) as f: j=json.load(f)
with rasterio.open(p) as d:
 arr=d.read(1); aoi_n=int(np.count_nonzero(arr!=255)); joint_n=int(np.count_nonzero(arr==1)); gap_n=int(np.count_nonzero(arr==0))
print('validated',aoi_n,joint_n,gap_n,j['counts']['aoi_pixels'],j['counts']['joint_valid_aoi_pixels'],[os.path.getsize(os.path.join(w,x)) for x in ['coconino_joint_coverage.json','joint_coverage.tif','fitness_for_use.md']])