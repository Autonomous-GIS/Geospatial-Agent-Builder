# Methods — King County terrain steepness by land cover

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
