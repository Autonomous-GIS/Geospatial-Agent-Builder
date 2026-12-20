# Methods: mapped roads and developed land in Maricopa and Coconino Counties

## Question and estimands

This is a descriptive comparison of the supplied mapped road centerlines with categorical land cover. It does **not** estimate paved/right-of-way area, traffic, accessibility, road-caused land conversion, or ecological effects.

The principal measure is the share of valid mapped road-centerline length whose sampled land-cover class is developed (codes 21–24). The land-cover denominator is valid raster area (nonzero pixels). A complementary enrichment ratio is (developed-class road-length share)/(developed land-area share). Ratios above 1 mean centerlines intersect developed classes more often than the developed share of valid land area—not a causal effect. At subcounty scales, the relationship is also described by Pearson and Spearman correlation between grid-cell developed-area share and classified road-length density. These grid statistics are descriptive and spatially autocorrelated; no p-values or independent-observation inference are claimed.

## Inputs and source limits

Inputs in `AGENT_DATA_DIR`:

- `roads_az.gpkg`, layer `roads`: 480,810 Arizona features, LineString, EPSG:4326; fields include LINEARID, RTTYP, MTFCC, and county_geoid. Used target-county features: 124,908 tagged 04013 and 50,625 tagged 04005 before boundary clipping. All mapped road categories are included; no hierarchy filter was applied. No road-source date, completeness statement, or land-cover temporal alignment was supplied.
- `landcover_az.tif`: one-band uint8 raster, EPSG:5070, 30 m × 30 m, 22,528 × 24,576; value 0 is nodata. Classes 21, 22, 23, 24 are interpreted as developed (NLCD-style developed open space through high intensity); other nonzero values are treated as non-developed for this binary comparison. This interpretation is based on familiar class-code conventions, not an included legend. Raster acquisition/classification date and source are unavailable.
- `counties.geojson`: U.S. county boundaries, EPSG:4326; selected GEOIDs 04013 and 04005.

The absent source dates/legend and road completeness metadata are material limitations. Results should be read as analysis of these supplied files, not a claim about a specific year or a complete physical road network.

## Preparation and computation

1. County polygons and roads were transformed (not relabeled) to EPSG:5070, a regional equal-area CRS appropriate for Arizona area aggregation and local planar length/grid work. Each selected road was intersected with its GEOID county boundary; empty/zero-length results were excluded. Geometry checks found no invalid/empty source lines among the selected records. Clipped feature counts: Maricopa 124,816; Coconino 50,572. No repeated LINEARID values were found in the selected county records.
2. County land-cover support was masked to the county polygon at raster pixel-center inclusion (`all_touched=False`). Zero/nodata pixels were excluded. Developed area is the count of codes 21–24 × 900 m². The valid-area denominator therefore excludes nodata/outside-raster support.
3. For road-class lengths, each clipped line was partitioned into equal-length subintervals no longer than 15 m; the midpoint of each interval was assigned the raster cell containing it. Interval length was accumulated by that cell's value. This is a sampled approximation to centerline length by raster class, not exact vector/pixel boundary intersection. Road segments with value 0/outside raster are unclassified, not non-developed.
4. County summaries are calculated from the clipped county road network and county-valid land pixels. For subcounty summaries, the same measures were aggregated into county-clipped regular square grids of 5 km and 20 km, aligned to multiples of the stated scale in EPSG:5070. Land-cover shares are based on valid pixel centers; road length is assigned by interval midpoint to the corresponding cell. Cells with valid land pixels but no roads are retained with zero road density.
5. Grid correlations use classified road length (nonzero raster support) per valid land km² and developed land-area share across cells. They are descriptive summaries, not causal/statistical inference. County aggregates have no within-county correlation (there is only one county observation per county).

## Results and scale sensitivity

See `road_development_sensitivity.csv`. Key values:

- Maricopa: 75.78% of classified mapped centerline length is over developed classes; 14.23% of valid land area is developed; developed-road-share / developed-area-share = 5.32.
- Coconino: 18.31% of classified mapped centerline length is over developed classes; 1.00% of valid land area is developed; ratio = 18.36.
- County-clipped grid correlations of developed land share with classified road density are positive in both counties and both resolutions. Maricopa Pearson r = 0.966 (5 km) and 0.987 (20 km); Coconino r = 0.624 and 0.624. Spearman rho is also positive at both resolutions (Maricopa 0.841/0.862; Coconino 0.610/0.727).

The **direction for raw centerline share and for within-county grid correlation is stable across the two grid resolutions**: Maricopa is higher. The broader county comparison is **not stable to metric choice**: Maricopa has much more developed land and a larger absolute share of roads crossing developed classes, while Coconino has the higher road-to-developed-land enrichment ratio. This reversal is expected when comparing absolute concentration versus relative concentration in a sparsely developed county; it does not imply Coconino has more developed land or more road length on developed land. So report “stable” only for the stated raw-share/correlation measures, not as a metric-independent conclusion.

A sampling check at ≤30 m rather than ≤15 m changed developed-class road shares by only +0.0025 percentage points in Maricopa and +0.0023 points in Coconino. This indicates low sensitivity to the tested interval choice, but does not remove raster class-boundary/positional uncertainty. Unclassified road support was negligible: approximately 0 km in Maricopa and 0.44 km in Coconino at the 15 m run.

## Validation and limitations

- Land-cover areas and road lengths were nonnegative; calculated shares lie in [0,1]. Classifiable developed and non-developed road lengths partition the valid sampled centerline length; the small unclassified remainder is separately reported.
- The 5 km and 20 km grid sums reproduce the county aggregates (subject to floating-point/sampling allocation), because the same grid support, county clipping and weighted line samples are aggregated.
- Raster and vector CRS were checked; all distance, length, and area operations used projected metre units. Raster nodata was excluded, not treated as a land-cover class.
- The grid correlations may be driven by settlement clustering and are subject to spatial autocorrelation and aggregation (modifiable areal unit) effects. There are only two county aggregates, so do not treat a county-level correlation or significance test as meaningful.
- No manual map inspection/reference overlay, exact raster-cell vector intersection, alternate road-source completeness test, or alternate land-cover legend/date validation was possible from the supplied inputs. A result change under another data source, classification year, road filter, or class crosswalk remains possible.

Software versions observed: GeoPandas 1.2.0, Rasterio 1.4.4. The method is reproducible from the supplied inputs and stated processing choices, but class semantics and temporal representativeness remain conditional on missing source documentation.
