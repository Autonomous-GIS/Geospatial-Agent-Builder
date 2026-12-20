import os, json, math
from pathlib import Path
import pandas as pd, numpy as np
W=Path(os.environ['AGENT_WORKSPACE']); df=pd.read_csv(W/'king_terrain_cover.csv'); groups=df[df.record_type=='group'].set_index('cover_group')
f=groups.loc['Forested (classes 41-43)']; o=groups.loc['Other land cover (all other valid classes)']; total=f.area_km2+o.area_km2
forest_pct=100*f.area_km2/total
# Synthetic verification of Horn derivatives after a uniform conformal projection scale factor.
def horn_slope(z,spacing=30.,k=.9996996404521238):
 z=np.asarray(z,float)
 gx=((z[:-2,2:]+2*z[1:-1,2:]+z[2:,2:])-(z[:-2,:-2]+2*z[1:-1,:-2]+z[2:,:-2]))/(8*spacing)*k
 gy=((z[:-2,:-2]+2*z[:-2,1:-1]+z[:-2,2:])-(z[2:,:-2]+2*z[2:,1:-1]+z[2:,2:]))/(8*spacing)*k
 return np.degrees(np.arctan(np.hypot(gx,gy))),gx,gy
flat=np.full((9,9),444.); sf,gxf,gyf=horn_slope(flat)
r,c=np.mgrid[:9,:9]; plane=.1*c*30 + .2*(8-r)*30
sp,gxp,gyp=horn_slope(plane); e=np.degrees(np.arctan(np.hypot(.1,.2)*.9996996404521238))
assert sf.max()==0 and np.allclose(gxp,.1*.9996996404521238) and np.allclose(gyp,.2*.9996996404521238) and np.allclose(sp,e)
assert len(df)==18 and int(f.n_cells+o.n_cells)==6358059 and df.slope_min_deg.ge(0).all() and df.slope_max_deg.le(90).all()
print('GROUPS\n',groups.to_string()); print('forest %',forest_pct,'deltas',{x:float(f[x]-o[x]) for x in ['slope_mean_deg','slope_median_deg','slope_p90_deg','slope_p95_deg']}); print('synthetic UTM-scaled test expected/calculated',e,sp.mean())
summary=f'''# Geographic summary — terrain steepness by 2024 land cover, King County, Washington

## Finding

For valid land-cover pixel centres within King County, forest-class cells (classes 41, 42 and 43) are steeper in this terrain analysis than the combined set of all other valid classes. The forest median slope is **{f.slope_median_deg:.2f}°**, versus **{o.slope_median_deg:.2f}°** for other classes (difference **{f.slope_median_deg-o.slope_median_deg:.2f}°**). Mean slope is **{f.slope_mean_deg:.2f}°** versus **{o.slope_mean_deg:.2f}°** (difference **{f.slope_mean_deg-o.slope_mean_deg:.2f}°**). The 90th percentiles are **{f.slope_p90_deg:.2f}°** and **{o.slope_p90_deg:.2f}°**, respectively.

| Group | Included area (km²) | Share | Cells | Mean | Median | 90th percentile | 95th percentile |
|---|---:|---:|---:|---:|---:|---:|---:|
| Forest classes (41–43) | {f.area_km2:,.2f} | {forest_pct:.1f}% | {int(f.n_cells):,} | {f.slope_mean_deg:.2f}° | {f.slope_median_deg:.2f}° | {f.slope_p90_deg:.2f}° | {f.slope_p95_deg:.2f}° |
| Other valid classes | {o.area_km2:,.2f} | {100-forest_pct:.1f}% | {int(o.n_cells):,} | {o.slope_mean_deg:.2f}° | {o.slope_median_deg:.2f}° | {o.slope_p90_deg:.2f}° | {o.slope_p95_deg:.2f}° |

The comparison represents **{total:,.2f} km²** in **{int(f.n_cells+o.n_cells):,}** land-cover cells. Evergreen forest (class 42) is the largest forest class, covering **{df[(df.record_type=='land_cover_class')&(df.class_code==42)].area_km2.iloc[0]:,.2f} km²**. “Other” is heterogeneous: it includes developed land, open water, shrub/scrub, grassland, agriculture, barren land, snow/ice, and wetland classes; it is not synonymous with urban land.

## Geographic interpretation and limits

King County spans Puget lowlands around Seattle in the west to Cascade foothills and mountain terrain in the east. The higher forest-cell slopes are consistent with forest cover being more prevalent in uplands, while developed, water, and some agricultural classes are common in flatter lowlands. This is a spatial association, not evidence that forest cover causes steep terrain; the classes are not matched for location, elevation, or other factors.

“Forested” is defined narrowly as standard classes 41 (deciduous), 42 (evergreen), and 43 (mixed). Class 90 (woody wetlands) is reported separately and counted as “other”; treating it as forested would change the grouping. Class labels follow conventional NLCD-style codes because the supplied land-cover raster has no embedded legend or identifying tags. The task-provided 2024 date is used, but the file does not independently establish the product or year.

Slope values are conditional on assuming the elevation raster's untagged numeric elevations are metres. Its vertical unit, datum, surface type, accuracy, and acquisition/provenance are not documented in the supplied raster. See `methods.md` for details. A diagnostic map was visually checked for gross clipping or alignment artifacts; this is not an independent terrain reference.
'''
(W/'geographic_summary.md').write_text(summary)
methods='''# Methods — King County terrain steepness by land cover

## Question and outputs

Compare calculated terrain steepness in forested and other 2024 land-cover cells within King County, Washington. The table `king_terrain_cover.csv` contains group and class summaries. `geographic_summary.md` reports the main result and interpretation. This is a raster-cell association, not a causal or matched-location comparison.

## Inputs and preflight

Inputs were read from `AGENT_DATA_DIR`; they were not modified.

- `counties.geojson`: EPSG:4326 county polygons. King County, Washington was selected by GEOID **53033** (state code 53), avoiding the separate King County, Texas feature.
- `landcover_wa.tif`: one-band `uint8`, EPSG:5070, 30 m grid, nodata 0. No band units, class legend, year, or product/source provenance tags were present. The task identifies the raster as 2024 land cover; that date is used as task-supplied information. Class numbers are interpreted by conventional NLCD-style codes, not by an accompanying raster legend.
- `elevation_wa.tif`: one-band `float32`, EPSG:4269, 1 arc-second geographic grid (about 31 m north-south and 21 m east-west near King County), nodata -9999. No elevation units, vertical datum, surface type (bare-earth vs surface), acquisition date, accuracy, or source provenance were recorded in raster tags. Elevations were **assumed to be metres** for metric slope. This is an unverified, material assumption.

## Spatial processing and masks

King County geometry was transformed to EPSG:5070. Cover pixels were included where their centres fall within the county polygon (`all_touched=False`) and the cover value is nonzero. The full 30 m land-cover grid was preserved for class assignment.

To calculate slope in a locally appropriate projected coordinate system, the elevation raster was bilinearly warped to a 30 m grid in **UTM zone 10N (EPSG:32610)**. That conformal projection avoids the substantial grid convergence of EPSG:5070 for directional gradients. The UTM raster extent included the county plus a 60 m buffer. Horn slope was then bilinearly sampled back to the land-cover grid so each cover pixel was paired with a slope value at its location. A uniform UTM projection scale correction (0.99969964 at the projected King County centroid) was applied to both gradient components; local variation in scale over the county is small but this single-centroid factor is an approximation. Elevation outside the county was retained in derivative neighborhoods at county edges.

NoData was not interpolated across. A slope value was retained only where the full 3 x 3 elevation neighborhood was valid and the reprojected slope was valid. Nodata cover value 0 was excluded. In this run, **6,358,059 of 6,358,059** county pixel centres with valid cover had valid slope support.

Primary cover groups are:

- **Forested:** classes 41 (deciduous forest), 42 (evergreen forest), and 43 (mixed forest).
- **Other:** all other observed valid codes. Woody wetlands, code 90, are deliberately kept separate from forest and counted as other.

The land-cover grid is 30 m in an equal-area CRS; each cell represents nominally 900 m². CSV area is cell count multiplied by 900 m² and converted to km².

## Slope definition and analysis scale

Slope is gradient magnitude as an angle in degrees:

` slope = atan(sqrt((dz/dx)^2 + (dz/dy)^2)) `

A **Horn 3 x 3 weighted finite-difference** gradient estimate was used on the 30 m UTM elevation grid. The gradient components were calculated using 30 m projected spacing and multiplied by the local UTM scale factor before conversion to degrees. Slope was bilinearly resampled to the land-cover grid. The 3 x 3 stencil has roughly a 90 m footprint, so this is a scale-specific terrain estimate—not a measure of every finer-scale slope. No smoothing beyond the bilinear DEM warp and slope resampling was applied. Aspect, curvature, and hydrologic products were not calculated.

## Statistics and CSV fields

For each broad group and each observed class, `king_terrain_cover.csv` reports cell count, represented area, mean, median, 90th and 95th percentile, minimum, and maximum slope (degrees). Statistics are unweighted across cells; because cells have equal nominal area, they are nominally area-weighted. Percentiles use individual cell values. `record_type` distinguishes `group` and `land_cover_class`; class fields are blank for group rows. `cover_group` and `class_name` document the classification.

## Validation performed

- Confirmed raster CRS, dimensions/resolution, transforms, nodata and available tags; selected Washington King County by GEOID.
- Confirmed all 16 nonzero cover codes in King County are represented as class rows, and all included cover pixels had valid full-neighborhood terrain support.
- Tested the Horn calculation on a flat (zero slope) and a known planar ramp; the 0.1 and 0.2 gradients were recovered with the expected slope after UTM scale correction.
- Reopened and checked the CSV: 18 rows (2 broad groups and 16 observed classes), group counts sum to 6,358,059, and reported slope ranges are within 0–90°.
- Visually inspected `king_terrain_diagnostic.png` for gross mask, edge, and pattern anomalies. County coverage appeared complete with no obvious clipping or NoData gaps. This is a visual check of the same inputs, not independent validation against reference terrain or land-cover data.

These checks support implementation and internal consistency, not source accuracy or classification correctness.

## Material limitations

1. **Unknown elevation unit/datum.** The calculation assumes metre elevations; if values use feet or another unit, slope values are materially biased. Obtain source metadata before treating the numeric slope as definitive.
2. **Unknown elevation surface and quality.** Bare-earth vs canopy/building surface, vertical datum, accuracy, acquisition, artifacts, and processing provenance cannot be verified. No accuracy claim is made.
3. **Land-cover vintage and legend are not embedded.** The 2024 date follows the task; standard class names follow conventional codes rather than a supplied legend. Class 90 handling is an explicit choice.
4. **Resampling and scale affect slope.** A geographic 1 arc-second DEM was bilinearly warped to 30 m UTM; Horn derivatives and bilinear resampling to the land-cover grid affect local gradients. Fine terrain features may be smoothed or unresolved. The UTM scale factor is represented by one centroid value.
5. **Spatial composition confounds the comparison.** Forest and other classes occupy different locations and landforms. The group difference describes co-occurrence, not an effect of vegetation. “Other” combines diverse classes.
6. **No independent reference check.** The synthetic, numerical, and visual checks do not establish absolute accuracy of either source raster.
'''
(W/'methods.md').write_text(methods)
# finalize factual record
p=W/'skill_task_state.json'; st=json.loads(p.read_text()); st['method']='Bilinearly warp elevation to 30 m EPSG:32610 UTM grid; calculate Horn 3x3 slope with local UTM scale correction; bilinearly sample slope onto EPSG:5070 land-cover cells and summarize within King County pixel-center mask.'; st['selected_method']=st['method']; st['verified_evidence']['projection_scale_factors_at_centroid']={'UTM10N_conformal_factor':0.9996996404521238}; st['verified_evidence']['group_statistics']={'forest':{k:float(f[k]) for k in ['n_cells','area_km2','slope_mean_deg','slope_median_deg','slope_p90_deg','slope_p95_deg']},'other':{k:float(o[k]) for k in ['n_cells','area_km2','slope_mean_deg','slope_median_deg','slope_p90_deg','slope_p95_deg']}}; st['validation_gates']['synthetic_derivatives']='Pass: flat and known plane tested using final UTM Horn workflow and UTM scale factor.'; st['validation_gates']['spatial_inspection']='Pass: diagnostic map visually inspected; no obvious county mask, clipping or missing-data artifact. Same-source check only, not reference validation.'; st['next_action']='Deliver updated CSV and documentation; disclose elevation-unit and land-cover provenance limitations.'; p.write_text(json.dumps(st,indent=2))
print('updated docs/record. final slopes: med',f.slope_median_deg,o.slope_median_deg,'means',f.slope_mean_deg,o.slope_mean_deg)
