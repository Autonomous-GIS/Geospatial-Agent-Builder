# Population proximity estimation with Python GIS

## Purpose and scope

Use this skill to estimate **how much of a defined population lies near** facilities, hazards, routes, or other geographic features; create distance-band summaries; and compare spatial coverage. It covers data choice, proximity metrics, population allocation, Python implementation, and validation. It does **not** equate proximity with use, quality, capacity, safety, realized access, or causal benefit.

No universal population dataset, distance threshold, allocation method, or CRS is correct for every application. If the task does not specify population definition/date, target features, distance metric, thresholds, or unit of analysis, ask where possible; otherwise state an explicit bounded assumption and do not silently invent substantive criteria.

## Population geography determines who is counted as near

**People do not live uniformly within census polygons or necessarily at the centers of population-grid cells.** A proximity estimate is a model of where a defined population resides or interacts with a facility/hazard under a particular spatial process. Formulate that process before choosing buffers, grid overlays or distance thresholds.

Identify which population is at risk or eligible, its age/reference period and residence or activity geography. A household survey area, census tract total, gridded residential population model and geocoded address layer have different observation support and biases. For a large rural polygon with water, mountains and a compact settlement, naive area weighting can allocate people to uninhabited places; a finer grid is not automatically more accurate unless its ancillary allocation model is credible.

Choose the actual relationship: radial distance for geometric screening; network travel for plausible services; flow/transport pathways for hazard exposure; or an explicitly defined corridor for planning. Select facility/hazard geometry (entrance, full footprint, source line), barrier policy, cutoff, origin model and whether per-feature opportunities or unique covered residents are the outcome. A resident may lie near several facilities but should count once in unique population coverage.

**Scientific decision record:** real population and source support, geographic interaction, target eligibility and dates, distance/threshold rationale, residential distribution model, overlap/double-count policy, missing coverage and what the resulting numbers can legitimately claim. Calculate after these choices; do not interpret a buffer count as observed service utilization or personal exposure.

## Start with the estimand

Write down, in plain language, what is being counted. Distinguish at least:

- **Unique people near any facility**: each person/population unit is counted once if its distance to the nearest eligible facility is within the limit.
- **Population near each facility**: each facility gets its own catchment count; summing counts can count one resident repeatedly.
- **People in distance bands**: mutually exclusive bands such as (0, 1 km], (1, 3 km], not overlapping cumulative buffers presented as separate totals.
- **Proximity coverage by area or group**: numerator and eligible denominator must share the same population definition, date, and geographic coverage.

Specify distance origin/target geometry (point, line, boundary, or service footprint), metric (straight-line, geodesic, network distance, or travel time), threshold boundary rule (e.g. `<=`), facility eligibility, study-area edge treatment, and whether the desired answer is counts, percentage, or both. A threshold is a substantive assumption; justify it from the use case or report a range.

## Choose the population representation

Choose the finest **defensible and time-aligned** population representation—not automatically the smallest pixel.

- **Population grid with per-cell counts** is convenient for raster catchment sums and location-sensitive patterns. Check vintage, resolution, count vs density units, CRS/affine transform, nodata, mask, and whether it is resident population or another concept. Fine-grained modeled grids can be wrong at cell/neighborhood scale even when their administrative totals are plausible; do not infer cell-level accuracy from nominal resolution.
- **Census polygons with counts** preserve official totals at their reporting geography. They do not reveal within-polygon settlement. Centroid assignment or a population-weighted point is a useful approximation, not an observed residence location. Area-weighted intersection assumes uniform population over each source polygon, often implausible in urban/rural mixtures.
- **Address, dwelling, or building points** can better locate residents only if counts/occupancy are available, coverage is known, and privacy/temporal limitations are handled. Building footprint alone is not a resident count.

Record source/provider, edition/vintage, reference date, population definition, resolution/areal unit, units, geographic coverage, missing-data convention, and whether counts are constrained to known totals. Validate source totals at a matching geography and date when possible. Compare a plausible alternative source or assignment where the conclusion is sensitive. A published simulation of one WorldPop workflow in urban Namibia found substantial cell-level errors under its modeled input conditions; treat this as evidence of a real risk, not as a universal error rate or a correction factor.

## Choose a proximity method

| Question | Suitable first method | Important limitation |
|---|---|---|
| “Within a radius as the crow flies?” | Planar buffer/distance in a locally appropriate projected CRS; geodesic distance for broad extents | Not route access; projection distortion and positional error remain |
| “How far along a road/path/network?” | Network shortest path using an appropriate connected graph and mode | Requires topology, direction/barriers, correct entrances, and a declared impedance |
| “Within a travel-time limit?” | Network or raster cost/travel-time surface with time/mode assumptions | Travel time depends on speeds, traffic, schedules, crossing/waiting and access assumptions |
| “Near a facility polygon/line?” | Distance to the actual geometry or its relevant entrance/service boundary | Replacing it with a centroid changes the question |

GeoPandas/Shapely geometry operations are planar and use CRS coordinate units; GeoPandas documents geographic-CRS distance results as inaccurate. Never interpret degree distances as meters. Reproject both datasets from correctly declared source CRS to a suitable projected CRS before planar buffers/distances, and confirm its linear units and area of use. `set_crs` declares what coordinates already mean; it does not transform coordinates. Use `to_crs` for transformation. For continental/global, polar, antimeridian, or otherwise broad extent, choose geodesic or regionally appropriate methods and test distortion rather than forcing one local projection. GeoPandas operations are 2D; Z is not included.

## Assignment and overlap choices

For an exact rasterized catchment, declare how cells are included. Center-in-polygon and all-touched rules differ: all-touched can overcount edge cells, while center rules can omit small zones. Neither is fractional allocation. For partial cells, compute an explicit fractional rule (and account for cell area/population distribution) rather than assuming a zonal sum is exact. A density raster must be converted to counts with ground cell area in compatible units; geographic-grid cell areas vary by latitude. Do not sum density values as people.

For census polygons, choose and report one of: whole-unit/centroid inclusion; weighted representative point; or fractional spatial overlay. Area fractions times count imply uniform within-unit population. A weighted point encodes a stronger location assumption, but can still misrepresent internal dispersion. Use population-weighted centroids only when the inputs and intended approximation support them.

For unique population near multiple facilities, dissolve/union catchments or calculate each population unit's minimum distance to all facilities, then count once. For counts per facility, preserve facility IDs and label totals as potentially overlapping. Equidistant nearest features may yield multiple matches in GeoPandas; choose a tie policy if one assignment is required. For disjoint bands, classify once using mutually exclusive interval edges; cumulative totals should be nondecreasing as thresholds grow.

## Python implementation patterns

Inspect installed package versions and data metadata first. Common stack: GeoPandas/Shapely/pyproj for vectors, Rasterio for raster metadata/windowing/masks, NumPy for arrays, and optionally rasterstats for per-zone raster summaries. Check current signatures; versions vary.

### Vector example: unique population points near any facility

This is a **planar straight-line** example. It assumes `pop` has one representative point per population unit and a nonnegative count column, and `fac` contains eligible facility geometries. It counts a population unit once if its representative point is within the radius of any facility. Replace the CRS and threshold with justified values; this does not fractionally allocate polygon residents.

```python
import geopandas as gpd

# Source layers must have valid, known CRS metadata.
# Choose a suitable local projected CRS for the study area, units in metres.
metric_crs = "EPSG:XXXX"  # placeholder: replace; never copy blindly
pop_m = pop.to_crs(metric_crs).copy()
fac_m = fac.to_crs(metric_crs).copy()

# Basic input diagnostics before analysis
assert pop_m.crs == fac_m.crs
assert pop_m.index.is_unique  # or use a stable unique source-unit ID
assert pop_m.geometry.notna().all() and fac_m.geometry.notna().all()
assert (pop_m["population"] >= 0).all()

radius_m = 1000  # illustrative only; specify/justify for the actual study
# Each population geometry gets distance to nearest facility geometry.
nearest = gpd.sjoin_nearest(
    pop_m[["population", "geometry"]],
    fac_m[["geometry"]],
    how="left",
    max_distance=radius_m,
    distance_col="distance_m",
)
# A left join may yield a null facility/distance for no match.
# A population point may have multiple rows for equidistant nearest facilities;
# count each source population record once, not once per matched facility.
covered_ids = nearest.index[nearest["distance_m"].notna()].unique()
covered = pop_m.loc[covered_ids, "population"].sum()
eligible = pop_m["population"].sum()
percent = 100 * covered / eligible if eligible else None
```

In production, preserve explicit stable source IDs rather than relying on DataFrame index; handle duplicate/tied rows by population-unit ID. Verify that `max_distance` and `distance_col` are in the projected CRS units. For facility-specific estimates use a spatial join against buffers or a distance matrix with facility IDs; avoid summing those overlapping facility estimates as unique residents.

For multiple cumulative cutoffs and non-overlapping bands, the supporting `population_summary.py` helper summarizes **already computed, one-per-population-unit nearest distances** and checks population conservation. It does not do geometry operations, fix tied facility joins, or infer distances:

```python
import pandas as pd
from population_summary import summarize_nearest_population
# Reduce equidistant facility ties to one nearest distance per unique source ID.
nearest_by_unit = nearest.groupby(level=0)["distance_m"].min().reindex(pop_m.index)
nearest_distances_in_metres = [None if pd.isna(d) else float(d) for d in nearest_by_unit]
summary = summarize_nearest_population(
    population=pop_m["population"].tolist(),
    nearest_distance=nearest_distances_in_metres,  # None if no eligible facility
    thresholds=[500, 1000, 3000],
)
```

Its interval convention is `[0, t0]`, then `(previous_threshold, next_threshold]`; therefore boundary values are counted once. Units of distances and thresholds must match.

For census polygon approximations, a representative point can be used instead of a centroid (which may lie outside its polygon), but neither is automatically population weighted. A weighted representative point can be built from smaller-unit population points `x_i,y_i` and counts `w_i` as `sum(w_i*x_i)/sum(w_i)` and `sum(w_i*y_i)/sum(w_i)` after projecting into a suitable metric CRS. It is still one point per source zone and cannot represent multiple settlement clusters.

### Raster example pattern

Before a zonal sum, verify raster CRS, transform, bounds, resolution, band, dtype, nodata, mask, and semantics (cell count vs density). Reproject catchment geometries to the raster CRS for rasterization; do not casually resample a population-count raster. Use a zonal-statistics tool or windowed Rasterio masking to sum valid cell counts, explicitly set and document `all_touched`/center-cell behavior, and check behavior for zones with no valid cells. If rasters need alignment, use a method appropriate to the variable: interpolation can alter counts; conserve totals or re-aggregate when resampling counts. For a density raster, integrate density over physical cell area, not merely sum cell values. Rasterstats provides zonal statistics including optional sums and exposes a center-cell default versus `all_touched` inclusion; check its installed version and nodata handling.

For catchment bands derived from cumulative catchments, union each threshold's facility areas and subtract the smaller cumulative area from the next, or assign each population cell/unit once by its minimum distance. Avoid adding raw facility catchment sums when catchments overlap.

## Common failure modes

- **CRS mistaken for coordinates or units:** setting CRS instead of transforming; meters assumed from degrees/feet; buffers wildly too large or small. Check source CRS, target CRS, units and known distance.
- **Wrong estimand:** network access described as Euclidean proximity, or proximity described as actual access/use. Name the metric literally.
- **Unjustified centroid/areal weighting:** treats each polygon as spatially homogeneous or representative; may create substantial boundary misclassification. Use finer data where justified and compare methods.
- **Double counting:** summing overlapping facility-level counts to claim unique covered residents. Union or nearest-distance assignment for unique people.
- **Wrong raster arithmetic:** summing densities, treating NoData as zero without justification, including masked cells, using the wrong band, or ignoring cell-area variation. Inspect metadata and reconcile totals.
- **Implicit raster edge rule:** center/all-touched choice alters totals and can miss small polygons or inflate edge counts. Report and sensitivity-test it.
- **Invalid/missing geometries, duplicates, ties, slivers:** can drop or multiply records. Log validity, exclusions, duplicate IDs, join cardinality, and tie behavior before/after processing.
- **False precision / ecological inference:** high-resolution outputs are still modeled/allocated values; do not report unjustified decimals or infer individual access from area summaries.
- **Study boundary truncation:** omitting facilities just outside the boundary can make in-boundary population seem underserved. Include a justified external search buffer/network context, while restricting population denominator to the target geography.

### Geographic population-distribution challenge

When present, inspect a rural polygon whose residents cluster in one village, an uninhabited water/parkland strip inside the buffer, a service across an administrative border and overlapping facility catchments. Compare area-weighted population estimates with a credible residential or gridded population alternative where available; check whether the ranking or covered population changes with cutoff, origin support or network barriers. Reconcile unique versus per-facility totals and preserve unsampled population as unknown, not zero. State which portion of geographic proximity is observed and which is allocated/modelled.

## Verification and expected outputs

A defensible run should yield a reproducible count/percentage or spatial summary, method metadata, and diagnostics—not just a map. At minimum:

1. **Schema/input checks:** IDs unique as required, valid/nonempty geometries, known CRS, nonnegative population, plausible extent and matching dates. Record null/invalid/out-of-scope exclusions.
2. **Distance checks:** known test pair produces expected distance; threshold-boundary test verifies `<` versus `<=`; map buffers/service areas and check extent; check CRS units and projection suitability.
3. **Population accounting:** reconcile input eligible total with output categories plus explicit excluded/NoData/outside components. Mutually exclusive bands should sum to the unique covered total and never exceed eligible population; cumulative coverage is monotone with distance. A full-coverage raster zone should reproduce the valid raster count total under the same inclusion/mask semantics.
4. **Spatial edge tests:** hand-check a facility exactly on threshold, overlapping catchments, equidistant facilities, a population unit straddling a boundary, a small catchment, and study-edge cases. Compare optimized spatial-index results to a simple brute-force/manual computation on a small fixture.
5. **Sensitivity:** where conclusions matter, vary plausible thresholds, population representation/resolution, representative-point/fractional assignment, raster edge rule, and Euclidean/network assumptions. Sensitivity ranges are not confidence intervals unless a statistical uncertainty model supports that interpretation.
6. **Output report:** define modeled population, source and vintage, area/denominator, method/CRS/units, threshold edge, allocation/overlap rule, output units, exclusions, limitations, and material sensitivity. State whether numbers represent unique residents, per-facility catchment populations, or opportunities.

Interpret results as a modeled spatial proximity estimate only. An address within a radius does not prove that a person can reach, afford, use, or receive a service.

## Evidence and scope notes

The GeoPandas nearest-join API documents CRS-unit distance results, multiple equidistant matches, and inaccurate distance calculations in a geographic CRS. The `rasterstats` maintainer documentation explains the center-cell versus all-touched rasterization trade-off. CDC's GIS training exercise illustrates the difference between Euclidean buffers and network service areas and uses weighted population centroids as an approximation. The cited WorldPop cell-accuracy study is specific to its simulated Namibia setting. These sources support the decisions described above but do not supply a universal threshold or guarantee accuracy for a particular dataset.

Further guidance: GeoPandas `sjoin_nearest` documentation (https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html); rasterstats manual (https://github.com/perrygeo/python-rasterstats/blob/master/docs/manual.rst); Thomson et al. 2022 (https://doi.org/10.1371/journal.pone.0271504); CDC proximity exercise (https://archive.cdc.gov/www_cdc_gov/dhdsp/maps/gisx/training/promodule3/Proximity_Exercise.pdf).

## Decision rules and supporting evidence

### pop-source-choose-validation

When: A task requires estimating people near a spatial feature and input population data are available in more than one form or at more than one spatial scale.

Action: Define the target population and date first; inspect whether the candidate data are observed/aggregated counts or modeled/disaggregated estimates. Prefer the finest defensible, time-aligned representation for location-sensitive proximity, but do not assume finer pixels imply more accurate counts. Validate geographic totals against source summaries and if conclusions matter at neighborhood scale, compare an alternate representation or disclose grid/census-unit allocation uncertainty.

Limits: The Namibia WorldPop simulation establishes plausible cell-level sensitivity in its setting, not a transferable error rate for other countries, datasets, or years. Preserve dataset name, version, vintage, count-versus-density meaning, CRS, and NoData semantics.

Check: Check positive/valid population values and units; aggregate the complete source coverage and compare with documented totals at matching geography/date (tolerance based on dataset method); rerun an important estimate with a reasonable alternate population source/resolution and report material differences.

Sources: [How accurate are WorldPop-Global-Unconstrained gridded population data at the cell-level?: A simulation analysis in urban Namibia](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0271504)

### metric-crs-choose

When: A proximity estimate needs a distance definition and location geometries.

Action: Choose straight-line distance only when radial closeness is the estimand; use a suitable local projected CRS for planar buffers/distances, with CRS linear units explicitly converted. Use geodesic methods for large/global spans and a defensible routable network with stated impedance and barriers for real-world route/travel-time questions. Represent points, lines, or polygons according to whether distance is to a location, route, or service footprint; do not substitute a centroid without justification.

Limits: Projected planar distances remain subject to projection distortion, topology, network completeness, and input positional error; GeoPandas planar operations ignore Z. Network travel time additionally requires valid connectivity, direction, mode, time, and speed/cost assumptions. No single CRS or threshold is universal.

Check: Inspect CRS and axis units before/after reprojection; sanity-check a known pair distance and buffer radius, inspect resulting extents on a map, and compare straight-line and network results where access is the intended concept. For broad extents, assess projection distortion or use geodesic calculations.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### assign-without-doublecount

When: Population units or raster cells intersect catchments, thresholds, or multiple facilities, requiring population totals or bands.

Action: Define the actual resident population, what 'near' means for the geographic service or hazard process, and whether the goal is unique residents or multiple potential opportunities. Select the population location model according to where people plausibly live, its observation accuracy and source vintage. Then choose grid-cell inclusion/fractional allocation, population-weighted origins or polygon overlay only when their within-unit distribution assumptions are defensible; make overlap and cross-boundary treatment explicit. For a regional count 'near any facility', dissolve/union catchments or assign each population unit once by minimum distance; do not sum per-facility counts unless counting person-facility opportunities is intended. Make mutually exclusive bands from cumulative threshold differences.

Limits: Uniform area weighting assumes uniform population density within source polygons and can badly misallocate population where settlement is concentrated. Center-cell and all-touched rasterization are distinct inclusion rules; all-touched may be edge-biased, and center rules can miss small polygons. Neither yields fractional cell population by itself.

Check: Test with a hand-constructed population grid and catchments, including exact-threshold cells, small polygons, overlap, and a cell split by a boundary. Confirm mutually exclusive band sums equal the eligible population assigned to the union (within intentional NoData/outside coverage), and ensure per-facility totals are not presented as unique people.

Sources: [python-rasterstats/docs/manual.rst at master · perrygeo/python-rasterstats](https://github.com/perrygeo/python-rasterstats/blob/master/docs/manual.rst)

### robust-python-pipeline

When: Implementing or debugging a Python GIS proximity workflow for vector/raster population data.

Action: Inspect metadata before spatial operations; align/reproject CRS rather than relabeling it, validate/repair geometry intentionally, and use spatial indexes/vectorized operations for scale. For vector nearest results preserve stable IDs and handle equidistant ties explicitly. For raster sums verify transform, CRS, band, NoData and whether pixels encode counts or density; convert density to cell counts using ground area as appropriate. Keep inputs immutable and log row/cell counts and exclusions.

Limits: GeoPandas and Shapely operate in 2D planar space; API behavior and signatures vary across versions, so check installed documentation. Raster operations may require aligned grids and explicit resampling; categorical count rasters must not be interpolated as continuous values.

Check: On a small synthetic sample, compare vectorized/indexed output with brute-force distances or manually computed overlap; test empty and invalid geometries, equidistant features, boundary equality, null/NoData and mismatched CRS. For raster aggregation, confirm cell count/NoData behavior and total population preservation under a full-coverage zone.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html), [python-rasterstats/docs/manual.rst at master · perrygeo/python-rasterstats](https://github.com/perrygeo/python-rasterstats/blob/master/docs/manual.rst)

### interpret-results-conditionally

When: Reporting or comparing estimated population proximity, especially for planning, policy, or equity claims.

Action: Call the result modeled residential population within a defined proximity threshold, not people with actual access or service use. State population vintage/definition, eligible denominator, distance metric, threshold inclusivity, allocation method, source coverage and exclusions. Report counts and percentages, compare plausible threshold and allocation alternatives, and explain whether the estimate counts unique residents or facility-population pairs.

Limits: Sensitivity analysis is not a confidence interval unless a justified probabilistic error model is specified. One empirical paper or modeled dataset does not establish an accuracy correction transferable to another place or time. Avoid causal/equity claims unsupported by design.

Check: Reproduce totals from the exported data, compare count with denominator and ensure percentages are within [0,100], check monotonic cumulative counts as thresholds increase, and display a sensitivity table/map whose definitions and caveats are explicit.

Sources: [How accurate are WorldPop-Global-Unconstrained gridded population data at the cell-level?: A simulation analysis in urban Namibia](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0271504)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The executable helper checks only accounting of already computed one-per-population-unit nearest distances and band thresholds; it does not validate geospatial distance calculations, CRS selection, rasterization, network routing, or population-source accuracy.
- All executable cases are self-authored; no independently supplied reference suite was configured, and no independent comparative evaluation against a baseline was performed.
- GeoPandas and rasterstats workflows are documented examples, not end-to-end tested against a particular dataset or software environment; the EPSG target is deliberately a placeholder and must be selected for the study area.
- Method guidance is general; spatial data, population vintage/definition, distance threshold, network model, and allocation must be chosen and validated for each task.
