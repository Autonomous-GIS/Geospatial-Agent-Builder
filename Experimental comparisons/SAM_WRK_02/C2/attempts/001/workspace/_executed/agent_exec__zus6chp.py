import os, json
from pathlib import Path
import pandas as pd
W=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(W/'king_terrain_cover.csv')
g=df[df.record_type=='group'].set_index('cover_group')
f=g.loc['Forested (classes 41-43)']; o=g.loc['Other land cover (all other valid classes)']
total=float(f.area_km2+o.area_km2); forest_share=100*f.area_km2/total
summary=f'''# Geographic summary — terrain steepness by 2024 land cover, King County, Washington

## Finding

On the analyzed 30 m land-cover grid, forest-class cells (classes 41, 42 and 43) are substantially steeper on average and at the median than other valid land-cover classes. The forest-class median slope is **{f.slope_median_deg:.2f}°**, compared with **{o.slope_median_deg:.2f}°** for other classes (difference **{f.slope_median_deg-o.slope_median_deg:.2f}°**). Mean slope is **{f.slope_mean_deg:.2f}°** versus **{o.slope_mean_deg:.2f}°** (difference **{f.slope_mean_deg-o.slope_mean_deg:.2f}°**). The 90th percentile is **{f.slope_p90_deg:.2f}°** in forest cells and **{o.slope_p90_deg:.2f}°** in other cells.

| Group | Included area (km²) | Share of analyzed area | Cells | Mean slope | Median | 90th percentile | 95th percentile |
|---|---:|---:|---:|---:|---:|---:|---:|
| Forest classes (41–43) | {f.area_km2:,.2f} | {forest_share:.1f}% | {int(f.n_cells):,} | {f.slope_mean_deg:.2f}° | {f.slope_median_deg:.2f}° | {f.slope_p90_deg:.2f}° | {f.slope_p95_deg:.2f}° |
| Other valid classes | {o.area_km2:,.2f} | {100-forest_share:.1f}% | {int(o.n_cells):,} | {o.slope_mean_deg:.2f}° | {o.slope_median_deg:.2f}° | {o.slope_p90_deg:.2f}° | {o.slope_p95_deg:.2f}° |

The comparison covers **{total:,.2f} km²** represented by **{int(f.n_cells+o.n_cells):,}** county-interior pixel centers. Evergreen forest (class 42) is the largest forest class ({float(df[(df.record_type=='land_cover_class')&(df.class_code==42)].area_km2.iloc[0]):,.2f} km²; mean slope {float(df[(df.record_type=='land_cover_class')&(df.class_code==42)].slope_mean_deg.iloc[0]):.2f}°). “Other” is heterogeneous: it includes developed land, water, shrub/scrub, grassland, agriculture, barren land, snow/ice, and wetland classes; it is not synonymous with urban land.

## Geographic interpretation and limits

King County spans the Puget lowlands around Seattle and western county through the Cascade foothills and mountain terrain to the east. The observed contrast is consistent with forest classes being more prevalent in steeper upland terrain and many developed, water, and agricultural cells occupying flatter lowlands. This is a spatial association, not evidence that forest cover causes steep slopes; terrain influences where land cover occurs, and the classes themselves are not matched for location or elevation.

Forest is defined narrowly here as the standard forest classes 41 (deciduous), 42 (evergreen), and 43 (mixed). Class 90 (woody wetlands) is listed separately and counted as “other”; including it in a forested grouping would change the comparison. All nonzero land-cover codes found in King County were represented in the class rows of `king_terrain_cover.csv`.

The land-cover raster has no identifying tags/legend in the supplied file. Its year is treated as 2024 as specified by the task, and its numeric codes are interpreted using standard NLCD-style class coding; the file alone does not independently verify product or vintage. Elevation unit/datum metadata are also absent. Slope was calculated assuming elevation values are metres. See `methods.md` for processing and uncertainty details; numerical slope values are conditional on that vertical-unit assumption.
'''
(W/'geographic_summary.md').write_text(summary)
methods='''# Methods — King County terrain steepness by land cover

## Question and outputs

Compare terrain steepness in forested and other 2024 land-cover cells within King County, Washington. Outputs are `king_terrain_cover.csv` (group and class summaries) and `geographic_summary.md` (geographic interpretation and headline results). The analysis is a raster-cell comparison, not a causal estimate or a comparison of matched locations.

## Inputs and preflight

All inputs were read from `AGENT_DATA_DIR`; no source file was modified.

- `counties.geojson`: EPSG:4326 county polygons. King County, Washington was selected by GEOID **53033** (Washington state code 53), avoiding the separate King County, Texas feature.
- `landcover_wa.tif`: one-band `uint8`, EPSG:5070, 30 m x 30 m grid, nodata 0. No band units, class legend, year, or product/source provenance tags were present. The task identifies this as 2024 land cover; that year is accepted as task-supplied information. Class numbers are interpreted according to standard NLCD-style codes, not a legend delivered with the raster.
- `elevation_wa.tif`: one-band `float32`, EPSG:4269, 1 arc-second geographic grid (about 31 m north-south and about 21 m east-west near King County), nodata -9999. No elevation units, vertical datum, surface type (bare-earth vs surface), acquisition date, accuracy, or source provenance were recorded in raster tags. For a metric slope calculation, elevations were **assumed to be metres**; this is an unresolved, material assumption, not verified metadata.

The elevation values were warped to the land-cover grid using bilinear resampling, with the target CRS, transform, and 30 m cell alignment taken from the land-cover raster. Computation was limited to the King County bounding window plus a one-cell halo, while retaining terrain outside the county where needed to calculate boundary-cell derivatives. No further smoothing or sink conditioning was applied.

## County and cover masks

The King County polygon was transformed to EPSG:5070. Land-cover pixels were included where their **centres** fall within the county polygon (`all_touched=False`) and the land-cover value is nonzero. Each valid code was retained for class-level reporting. Primary groups are:

- **Forested:** 41 deciduous forest, 42 evergreen forest, 43 mixed forest.
- **Other:** every other valid code. In particular, code 90 woody wetlands is kept distinct and assigned to “other,” not included in the forest definition.

This produced 6,358,059 in-county pixel centres with valid cover. All had valid warped elevation support for the complete 3 x 3 terrain stencil. At 30 m equal-area-grid cell size, each cell represents nominally 900 m²; the CSV area is cell count x 900 m², converted to km².

## Slope method and scale

Slope is the gradient magnitude expressed as an angle in degrees:

` slope = atan(sqrt((dz/dx)^2 + (dz/dy)^2)) `

A **Horn 3 x 3 weighted finite-difference** estimate was used. Horizontal distances are from the projected 30 m grid. Because EPSG:5070 is not conformal, its local projection scale factors at the King County centroid were applied to the east-west and north-south gradients (parallel 1.00637; meridional 0.99367). These single-location factors are a small local correction, not a spatially varying ground-distance solution. The derivative uses a 3 x 3 neighborhood (roughly a 90 m footprint); the result is therefore a scale-specific estimate, not a slope at every finer terrain scale. Aspect and curvature were not calculated.

A cell was eligible for slope only where all nine warped elevation cells in its stencil were valid. NoData was not interpolated across. County-edge terrain outside the county polygon was allowed in neighboring cells of the stencil so that the boundary cells were not treated as artificial edges. Each included cover cell had complete valid stencil support in this run.

## Statistics and CSV schema

For each of the two groups and each observed land-cover class, the CSV reports cell count, represented area, mean, median, 90th and 95th percentile, minimum, and maximum slope (degrees). Statistics are unweighted across cells; since every cell is the same nominal 900 m² equal-area cell, these are also nominally area-weighted summaries. Percentiles are calculated over the individual cell values. `record_type` distinguishes `group` from `land_cover_class`; class fields are blank on group rows. The `cover_group` and `class_name` fields document classification.

## Validation performed

- Confirmed input CRS, dimensions/resolution, transforms, nodata and band tags, and selected the Washington King County feature by GEOID.
- Checked all observed nonzero King County land-cover codes and verified every included cover cell had valid elevation support for the full stencil; 6,358,059 of 6,358,059 were eligible.
- Tested the Horn implementation on a constant flat (zero slope) and a synthetic plane with known east and north gradients (0.1 and 0.2); recovered gradients and the analytically expected 12.6044° slope.
- Reopened and checked the CSV: 18 rows (2 group and 16 observed class rows), positive cell counts, group counts summing to 6,358,059, and slope summaries within 0–90°.

No independent elevation reference, visual terrain/control inspection, or independent software implementation was available. These checks establish implementation and internal consistency, not source-data accuracy or ecological interpretation.

## Material limitations

1. **Vertical unit is unknown.** Metric horizontal distances were used with elevations assumed in metres. If the input values are feet or another unit, the reported slopes are biased; obtain source metadata before treating the values as definitive.
2. **Surface and quality are unknown.** Bare-earth vs canopy/building surface, vertical datum, vertical accuracy, acquisition, artifacts, and preprocessing cannot be verified from supplied metadata. No accuracy claim is made.
3. **Land-cover vintage and legend are not embedded.** 2024 and standard class meanings follow the task and conventional codes, not independently verifiable input provenance. Class 90 handling is an explicit analytical choice.
4. **Resampling and scale affect derivatives.** The geographic 1 arc-second DEM was bilinearly resampled to a 30 m equal-area grid before the Horn derivative. Interpolation and the 3 x 3 kernel can alter local slopes and smooth or miss features. Projection scale correction uses the county-centroid factors throughout.
5. **Spatial composition confounds the comparison.** Forest and other cover occupy different locations and landforms. Group differences describe co-occurring land cover and calculated terrain, not vegetation effects. “Other” combines diverse land-cover types.
6. **No independent spatial reference check.** Numerical and synthetic tests do not establish the correctness or absolute accuracy of the input DEM or land-cover classification.
'''
(W/'methods.md').write_text(methods)
# mark factual work record complete, preserving unresolved evidence caveats
p=W/'skill_task_state.json'; st=json.loads(p.read_text()); st['completed_operations'] += ['Ran constant-flat and analytically known planar Horn tests; reopened and checked CSV schema, counts and slope range.','Wrote methods.md and geographic_summary.md with unit, provenance, scale, classification and interpretation limitations.']; st['validation_gates']={'grid_and_masks':'Pass: output support uses 30 m EPSG:5070 land-cover alignment; 6,358,059/6,358,059 county pixel centers have complete 3x3 elevation support.','synthetic_derivatives':'Pass: constant flat yields 0 slope; planar gradients (0.1,0.2) recovered with expected 12.6044 degrees.','numerical_output':'Pass: 18 CSV rows; group counts total 6,358,059; slope stats bounded 0–90 degrees.','source_metadata':'Unresolved: elevation vertical units/datum and surface/provenance unknown; land-cover vintage/product not independently tagged. Conclusions conditional on stated assumptions.'}; st['next_action']='Deliver king_terrain_cover.csv, geographic_summary.md and methods.md; state conditional source-data limitations.'; p.write_text(json.dumps(st,indent=2))
print('created',[(x.name,x.stat().st_size) for x in [W/'king_terrain_cover.csv',W/'geographic_summary.md',W/'methods.md',p]])
print('forest %, slope median',forest_share, f.slope_median_deg,o.slope_median_deg)
