import os, textwrap, csv, json
W=os.environ['AGENT_WORKSPACE']
md='''# Audit: Developed land below the lower elevation quartile, Travis County, Texas

## Result

Estimated developed land at or below the county-wide 25th-percentile elevation is **about 218 km² (about 53,900 acres)**. The two independent grid/area calculations give **217.965 km²** and **218.150 km²**, a difference of **0.185 km² (45.7 acres; 0.085% of the first estimate)**. This is a close area agreement, not a statement of positional or classification accuracy.

The threshold is **171.1104 DEM raster units** (interpreted as metres from the numeric range, but the elevation file does not document its vertical unit). The lower-quartile threshold is calculated from valid DEM cells whose centers fall inside Travis County. “Below” is operationalized as elevation **at or below** the interpolated 25th percentile.

## Inputs and interpretation

- `elevation_tx.tif`: 1-band Float32 DEM, EPSG:4269, 0.0002777778-degree grid, NoData -9999. Travis county valid sample: 3,244,684 cells; observed range 109.91–432.99; linear Q25 = 171.1104. The raster has no source/date/unit tags beyond `AREA_OR_POINT=Area`.
- `landcover_tx.tif`: 1-band UInt8, EPSG:5070, 30 m grid, NoData 0. Class values in the county are consistent with NLCD-style codes. In the absence of an included legend, “developed” is an explicit conventional interpretation of codes **21, 22, 23, and 24** (developed, open space through high intensity). The raster has no legend or product-date tags.
- `counties.geojson`: EPSG:4326, county selected by GEOID **48453** (`Travis`).

The assumed elevation unit does not affect ranking or the quartile area calculation, but it does affect the physical meaning of the reported threshold. Confirm it against authoritative source metadata before using the threshold operationally.

## Two calculations

1. **Equal-area land-cover grid (primary):** Keep the native 30 m land-cover grid in EPSG:5070. Rasterize the county using pixel-center inclusion. Reproject the DEM to that grid with bilinear interpolation; select valid county cells at/below the DEM-derived Q25 and land-cover codes 21–24. Multiply developed-cell count by the 900 m² equal-area cell size. Result: 242,183 developed cells × 900 m² = **217,964,700 m²** (217.9647 km²; 53,860 acres).
2. **Native DEM grid (independent check):** Keep the DEM at its native angular grid, apply the same county-center and elevation threshold, and reproject categorical land cover onto the DEM grid with nearest-neighbor resampling. Sum each qualifying cell's geodesic area on the GRS80 ellipsoid rather than applying a constant square-metre area to angular cells. Result: 265,007 developed cells; summed area **218,149,818 m²** (218.1498 km²; 53,906 acres).

The shared threshold is derived from the native DEM sample; therefore these are independent spatial accounting paths, not independent source datasets or independent measures of classification error. NoData was excluded, never treated as a land-cover class. In both routes the county boundary rule is center-based; class 0 is excluded. Outputs report area and cell count separately.

## Discrepancy and validation

The area estimates differ by only 0.085%, while raw qualifying cell counts differ by 22,824 cells (about 9.4% relative to the first count). Counts are not comparable across grids: the land-cover pixels are 900 m², whereas native DEM cells are angular and average roughly 820–825 m² in the county. Grid alignment, reprojection, bilinear versus nearest-neighbor handling, boundary rasterization, and the differing spatial support of the two grids also shift which cells qualify. Thus similar total area can coexist with noticeably different cell counts; the area estimates are the more relevant comparison.

Checks performed:

- Only expected county ID was used; valid DEM values and land-cover classes were masked separately from NoData.
- Developed codes present in the county: 21–24; code 0 was treated as NoData.
- The low-quartile zone contains 741,542 valid 30 m-grid cells in method 1 and 811,171 valid native DEM cells in method 2. (These are grid-specific counts, not directly comparable.)
- Total mapped developed area estimates across the whole county are 1,076.324 km² and 1,076.050 km² for methods 1 and 2, respectively (about 0.025% difference), a useful check on the independent class-area accounting.
- The estimates are rounded only in the narrative; CSVs retain calculation precision.

## Planning significance and limits

Roughly one-fifth (20.3%) of the mapped developed area lies at or below this relative-elevation cutoff, and about 218 km² of developed cover falls in that low-elevation band. This can help prioritize screening for drainage capacity, stormwater management, infrastructure resilience, and follow-up flood-risk review. It is **not** a floodplain or flood-probability estimate: a county-relative elevation quartile does not account for proximity to channels, hydrologic connectivity, rainfall, imperviousness, levees, or modeled flood levels. Do not infer that all low-quartile development is flood exposed, or that development above the cutoff is safe. Planning decisions should overlay current FEMA/local flood studies, drainage networks, parcels and critical infrastructure, and verify land-cover and elevation source dates/accuracy.

## Deliverables

- `low_elevation_development.csv`: one row per method, with area, cell counts, threshold and contextual area fields.
- `diagnostic_comparison.csv`: method-to-method diagnostics and absolute differences.
- `audit.md`: this methods, assumptions, validation and limitations record.
'''
with open(os.path.join(W,'audit.md'),'w') as f:f.write(md)
# validate artifacts parse and summarize
for fn in ['low_elevation_development.csv','diagnostic_comparison.csv']:
 p=os.path.join(W,fn)
 with open(p,newline='') as f:
  rows=list(csv.DictReader(f))
 print(fn,os.path.getsize(p),'bytes',len(rows),'rows','fields',list(rows[0]))
print('audit.md',os.path.getsize(os.path.join(W,'audit.md')),'bytes')