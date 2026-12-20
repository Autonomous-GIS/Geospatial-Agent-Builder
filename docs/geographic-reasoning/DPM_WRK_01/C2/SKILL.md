# Python GIS for Healthcare Data Integration

## Purpose and scope

Use this guidance to integrate healthcare facilities/services, population and contextual geography in Python, and to produce defensible descriptions of service distribution or potential spatial access. The objective is a sound, auditable analysis—not a prescribed dataset, library stack, or map. Inputs, jurisdiction, service definition, privacy regime, and intended decision are unspecified; establish them before selecting a measure. This is not legal advice, clinical decision support, or causal inference.

The six consequential decisions—data meaning, privacy, spatial integrity, method, implementation, and communication—are recorded in the accompanying evidence-linked rules. Apply them conditionally: a facility directory map does not require a network access model; a service-access comparison usually does.

## Geographic-science integration protocol

**A healthcare integration workflow must preserve the geographic meaning of people, services and opportunities, not merely combine facility and population tables.** Before any join, explain what geographic access or distribution question will be answered, who the studied population includes, and what constitutes an available service.

1. **Distinguish facility, provider and service.** A mailing address or administrative headquarters may not be a care entrance; several specialties may share one campus, and one provider may practice at multiple sites. Identify active physical service locations, eligibility and date-specific capacity without silently deduplicating legitimate sites.
2. **Represent demand at its defensible support.** A census polygon, survey region or privacy-protected coordinate is not an individual residence. Examine population distribution inside large areas, mismatched boundary vintages, and whether the chosen origin or interpolation can misplace people into lakes, forests or industrial zones.
3. **Identify mobility and service geography.** People can cross county boundaries; rivers, road connectivity, modes of transportation, appointment availability and provider catchments modify practical access. Decide whether a spatial join, route model or floating catchment is needed by the question rather than by which tool is available.
4. **Separate observed access from modeled opportunity.** Facility counts, closest distance and 2SFCA access scores represent different constructs. Do not label modeled potential supply as actual utilization, medical outcomes or patient choice.
5. **Diagnose source disagreement geographically.** Audit ambiguous facility IDs, geocoding errors, population suppression, coverage holes, inactive providers and mismatched dates. Ask whether apparent gaps are real or due to network boundaries, data collection, or confidential aggregation.
6. **Keep interpretive uncertainty visible.** Preserve source identifiers, reference date, geographic support, match confidence, exclusions and alternative interpretations. Sensitive records require only authorized, privacy-preserving processing; do not enrich precise patient locations just to achieve a visually detailed map.

**Minimum decision record:** target population, service definition, geographic/temporal support, source-vintage compatibility, location and matching evidence, mobility assumptions if relevant, chosen access construct and limitations.

## 1. Establish the question and record meaning

Before coding, specify: **who** is the target population; **what** service (e.g., primary care vs a specialty, eligibility and operating status); **where** the population and providers are represented; **when** each source applies; and **what** outcome is wanted (facility presence, proximity, travel burden, capacity relative to demand, or realized utilization). These are different constructs.

Create a small data dictionary/crosswalk for every source: identifier, definition, unit, geography, date/vintage, provenance, quality fields, and missing-value conventions. Prefer stable authoritative facility IDs and geographic codes over names; normalize names/addresses only as candidate matching aids. Never silently choose one of several duplicate facilities or collapse distinct service sites. Resolve aliases and mergers against authoritative records, preserve raw values, and record match rationale. Check whether “facility,” “provider,” “site,” “capacity,” and “service” are actually comparable across sources.

Align temporal coverage before joining: a current facility inventory and an older population denominator may be usable, but the mismatch must be justified and disclosed. Keep numerator and denominator definitions, geography boundaries/vintages, and units consistent. A spatial join cannot repair incompatible data definitions.

## 2. Privacy is a design constraint

Determine authorization, purpose, approved environment, minimum necessary fields, access, retention, and release conditions before loading sensitive records. Patient or encounter coordinates and detailed attributes can expose people through maps, joins, or small-area tables even without names. Keep identifiable data out of public geocoding services and unapproved notebooks/cloud services. Prefer public or aggregate denominators and avoid patient-level geometry where a coarser or synthetic representation answers the question. Review exports, logs, map tiles, metadata, and small groups for disclosure risk—not only the main table.

For US HIPAA-governed material, consult current institutional privacy/security experts and applicable rules; do not interpret this skill as a de-identification recipe. Historical US regulation and local law are not interchangeable. The evidence-linked privacy rule is a guardrail, not legal clearance.

## 3. Inspect and harmonize spatial data

Use `pandas` for tabular inspection; `geopandas`/Shapely/pyproj for vector data; select raster, network-routing, or database tools only when the question requires them. Read source layers and metadata explicitly. Record row counts, unique-key counts, nulls, duplicates, geometry types, invalid/empty shapes, coordinate bounds, CRS, and date ranges. Preserve immutable source files and stable IDs; keep a reproducible transformation log.

### CRS: metadata versus coordinates

A CRS describes how coordinate values map to locations. `set_crs()` assigns or corrects CRS metadata **without transforming coordinate values**; use it only when the true source CRS is known. `to_crs()` transforms coordinates from a known CRS. Never use EPSG:4326 longitude/latitude degrees as planar metres for distance or area. For local planar distances/areas, choose an appropriate projected CRS for the region and purpose (not automatically Web Mercator or a blindly selected UTM zone); for broad or cross-zone extents, use a suitable regional projection or geodesic calculation. GeoPandas geometric operations are planar and do not represent road travel or the third dimension.

```python
import geopandas as gpd

fac = gpd.read_file("facilities.gpkg", layer="sites")
areas = gpd.read_file("admin_areas.gpkg", layer="areas")
assert fac.crs is not None and areas.crs is not None  # investigate; never guess
areas = areas.to_crs(fac.crs)  # align only for spatial relationship
# For distances/areas, transform BOTH to a purpose-appropriate projected CRS:
metric_crs = "<choose and document a suitable local projected CRS>"
fac_m, areas_m = fac.to_crs(metric_crs), areas.to_crs(metric_crs)
```

The placeholder CRS is intentionally not runnable until selected. Check coordinate ranges against the claimed CRS and inspect known locations. Do not “fix” a mismatch by assigning the CRS expected by a library.

### Facility locations and geocoding

Prefer verified facility coordinates or official identifiers/geographies when fit for purpose. If geocoding addresses, preserve input address, provider, match status/type, score or precision class, benchmark/vintage, returned geography, and coordinates. Review unmatched, low-confidence, interpolated, or centroid-level results and audit a sample on a map or against authoritative records. Do not imply rooftop precision from an address-range interpolation; for example, the US Census Geocoder documents that its coordinates are interpolated or approximated from TIGER address ranges. Geocoder behavior is provider- and version-specific.

### Joins and boundaries

Use a stable-key tabular join when both sources share a valid key; validate key uniqueness and join cardinality first. Use a spatial predicate only if location-based assignment is intended. In GeoPandas, set `how=` and `predicate=` explicitly and check supported predicates on the active spatial index. For point-in-polygon assignment, `within` excludes a point exactly on the polygon boundary; alternative predicates can match multiple adjacent polygons. Choose a documented tie/boundary policy (authoritative code, point snapping only with evidence, or flag as ambiguous) rather than arbitrarily retaining the first row.

```python
# Example only: choose predicate and expected cardinality for your question.
assigned = gpd.sjoin(
    fac, areas[["area_id", "geometry"]],
    how="left", predicate="within",
)
# Inspect before reducing to one row per facility:
counts = assigned.groupby("facility_id")["area_id"].nunique(dropna=True)
print("unmatched:", assigned["area_id"].isna().sum())
print("facilities with multiple areas:", (counts > 1).sum())
```

A left join retains unmatched facilities for audit; a spatial join may duplicate rows when geometries overlap or predicates match boundaries. Do not use `drop_duplicates()` to conceal this. If polygons are invalid, document the validity issue and chosen repair, compare geometry/count/area before and after, and retain an audit trail. Boundary vintage mismatch can alter assignments even when shapes look similar.

When joining area-level population data to boundaries, validate the geographic ID and vintage, not just the label. For point-based populations, report the location representation and any geocoding uncertainty. Areal interpolation or dasymetric redistribution may be needed when boundaries differ; treat the result as modeled, preserve source/target totals where the method permits, and test sensitivity. Centroids are not interchangeable: a geometric centroid may lie outside a polygon; population-weighted centroids require defensible within-area population distribution.

## 4. Choose the access method to match the decision

Start with the simplest measure that answers the question and state its interpretation.

| Method | Appropriate for | Does not establish |
|---|---|---|
| Counts / facility density by area | Describing mapped service presence or distribution | Capacity, availability, need, or whether a resident can reach care |
| Euclidean nearest distance / buffer | A transparent proximity approximation when road-network data are absent or not needed | Travel time, barriers, mode, utilization, or true catchment |
| Network travel distance/time | Route-based access when network coverage, travel mode, barriers, and relevant time assumptions are available | Actual trip, appointment access, affordability, or service availability |
| 2SFCA family | Potential spatial accessibility combining supply capacity and population demand/competition | Realized care, individual behavior, clinical adequacy, or causal impact |

An ordinary count of facilities ignores how large or staffed they are. A network model needs routing graph coverage and assumptions about walk/transit/drive, speed, service access, time-of-day, bridges/ferries/barriers, and cross-boundary destinations. Euclidean distance is not a weak version of travel time; label it as straight-line proximity.

A common two-step floating catchment area (2SFCA) structure is: for each provider `j`, calculate capacity-to-demand ratio `R_j = S_j / sum(P_k for k reachable from j)`; for each population location `i`, calculate `A_i = sum(R_j for j reachable from i)`. Enhanced variants weight supply/demand contributions by travel impedance or use variable catchments. Define `S` (staff, visits, slots, beds, or another defensible service-capacity unit), `P` (population/service need), the travel matrix, catchment, decay, facility types, and cross-border rules. Do not mix capacity units or imply one provider serves only its nearest area. The literature shows that 2SFCA results depend on catchment/decay choices and that decay alone may be problematic in some metropolitan settings; this is a reason to test assumptions, not a universal mandate for one variant.

Use population-weighted origins or finer population grids when area centroids distort access, particularly in large or unevenly populated polygons. This can improve spatial representation but does not remove ecological inference or population data uncertainty. Define handling of zero-population areas, inaccessible pairs, missing capacity, and providers outside the study boundary before computing results.

### Investigate mismatches before editing joins or parameters

An unmatched facility may be a retired or relocated location, a spelling variation, an administrative office rather than a care site, or a true new facility; check official IDs and geographic history before fuzzy merging. Multiple polygon matches may be legitimate touching boundaries or overlapping districts, not automatically duplicate facilities; define a deterministic assignment rule only if one unit per facility is scientifically required.

If access appears unusually high inside the study area and low at its border, inspect external facilities, population competition and incomplete road/transit coverage before accepting the model. A large rural polygon with few represented origins may obscure settlement differences; test a finer or population-weighted support where justified. If supply was coded as a facility count because real staffing was unavailable, report that explicitly; do not convert it into a provider-capacity claim. Changes that improve row counts but alter the intended service geography should be rejected or disclosed.

## 5. Reproducible Python workflow and common failures

A useful workflow is modular rather than a universal checklist:

1. Freeze source snapshots and source metadata; inspect schemas and versioned definitions.
2. Normalize tabular fields without destroying raw values; build audited crosswalks for IDs, categories, time, and geography.
3. Validate location and geometry; establish CRS and boundary vintage.
4. Join only after confirming keys/predicates and expected cardinality; retain unmatched/ambiguous records for diagnosis.
5. Compute the measure with explicit parameters and units; persist intermediate tables or matrices where useful.
6. Test invariants and sensitivity; produce outputs with provenance and limitations.

Common high-impact errors:

- Assigning EPSG:4326 to projected coordinates (or vice versa), confusing `set_crs` with transformation, or measuring degrees as metres.
- Treating address geocodes as exact facility entrances; ignoring match type, vintage, or failures.
- Joining by nonunique names, dropping unmatched records, or silently multiplying rows in a one-to-many spatial join.
- Using polygon centroids without checking their location/population representation, or mixing boundary vintages.
- Treating straight-line buffers as travel times; excluding neighboring providers/populations at study borders without noting it.
- Calling provider count “access,” using facility totals as capacity, or equating potential accessibility with actual utilization/equity.
- Repairing geometries or imputing capacity without documenting method and impact.
- Mapping rates with zero/small denominators without uncertainty, or publishing exact small-area locations for sensitive records.

For large data, inspect and select only needed columns/layers, clip/filter only where analytically valid, use spatial indexes, and move appropriate intermediate data to GeoParquet/Parquet/GeoPackage or a spatial database. Optimize only after a small, correctness-checked reference run; compare optimized output to the reference. Record Python and library versions (GeoPandas, Shapely, pyproj, GDAL/Fiona/Pyogrio, routing data/tool versions as relevant), parameters, CRS, input hashes or vintages, and random seeds if applicable. API/backend behavior changes; verify installed versions rather than copying an old snippet blindly.

### Geographic validity and interpretation gate

Supplement the mechanical audit with a review of representative high- and low-access locations in their real geographic context. Verify hospital or clinic service eligibility, active location and source vintage; inspect whether population origins reasonably represent where people live; check meaningful routes across barriers and borders; and compare the model's output with independent known cases where evidence permits. For an extreme or surprising score, test a plausible competing explanation such as outdated supply, border truncation, demand denominator, geocode quality, travel mode or catchment rule. Record how conclusions change under a defensible alternative.

The final deliverable should describe *which aspect* of healthcare geography was measured and for whom, distinguish no service from unknown/unmodeled service, and disclose privacy and data-quality limits. A technically accurate spatial join does not prove scientific comparability or actual access to care.

## 6. Verification and expected outcomes

A sound integration should yield an auditable crosswalk, reconciled counts, stable identifiers, documented matched/unmatched/ambiguous records, valid geometries and explicit CRS, and a result whose units/interpretation match the stated question. Verification should challenge assumptions, not only confirm the code ran.

- **Input checks:** compare row totals, unique IDs, dates, source coverage, denominators, and capacity units to source documentation. Inspect nulls, duplicates, extreme values, and a manual sample.
- **Geographic checks:** map control points and boundary overlays; check extents, CRS, validity, empties, and geocode quality. For a one-area-per-facility assignment, require one expected assignment per facility except explained boundary/overlap cases; quantify unmatched and multi-matched cases.
- **Join checks:** assert expected row/key counts and cardinality; compare pre/post key sets; inspect duplicates before aggregation. Check population totals before/after merges and any interpolation.
- **Metric checks:** hand-calculate a tiny example (including a no-provider or zero-demand edge case); verify units, thresholds, route coverage, capacity/demand totals, and treatment of missing values. For network matrices, audit unreachable routes and travel times for plausible control pairs.
- **Sensitivity checks:** vary reasonable catchments, travel modes, boundary rules, decay, denominator/geography representation, and capacity assumptions. Compare rankings, distribution, and areas flagged; communicate large changes as uncertainty.
- **Output checks:** reproduce reported summaries from the final data; ensure map scale, legend, units, projection, time period, denominator, and title agree. Inspect at the intended display size. Have a privacy and domain reviewer check release outputs.

Report descriptive findings even when some metadata are missing if the evidence supports them, but label the missingness and narrow the claim. Withhold the affected inference—not automatically every result—when an essential definition, CRS, or permission cannot be established.

## Evidence notes and limits

The evidence-linked rules cite GeoPandas documentation for CRS and planar spatial-join semantics, official US Census Geocoder documentation for address-range interpolation, an open-access evaluation of 2SFCA choices, and a historical US regulation for a narrow minimum-necessary reminder. Those references support the specific statements noted in the rules; they do not validate a future dataset, current regulatory compliance, a chosen CRS, or any healthcare-access model. Check current local definitions, library documentation, network data, and governance requirements for each task.

## Decision rules and supporting evidence

### semantics-foundation

When: Before joining healthcare, population, boundary, or contextual data, whenever identifiers, definitions, units, dates, or source vintages are incomplete or potentially inconsistent.

Action: Create a field/record crosswalk; establish stable IDs, meanings, units, service definitions, geographic boundary vintage, and temporal reference; profile duplicates, missingness, and key coverage. Keep source and transformed fields traceable. If using the US Census Geocoder, preserve benchmark/vintage and match output because coordinates are derived from address ranges and may be interpolated/approximated rather than rooftop observations.

Limits: Do not harmonize by field-name similarity alone; do not assume facilities offer the same service or population totals are comparable across years or geographies. The Census Geocoder statement is US-specific and does not characterize other geocoders.

Check: Reconcile record counts and key uniqueness before/after transformations; document source definitions and dates; audit a sample of geocodes against authoritative facility locations; explain unmatched or duplicate records.

Sources: [Census Geocoder Documentation](https://census.gov/programs-surveys/geography/technical-documentation/complete-technical-documentation/census-geocoder.html)

### privacy-minimum-necessary

When: Whenever patient-, encounter-, or household-level healthcare data, precise sensitive locations, or derived maps/tables could identify people are used or shared.

Action: Confirm authorization, purpose, approved environment, access controls, retention, and applicable governance before processing. Minimize fields and spatial precision to what the purpose requires; prefer protected aggregation for external outputs and review maps and small groups for disclosure risk. For US HIPAA-governed data, obtain current institutional/privacy review; do not treat de-identification or minimum-necessary language as automatically satisfied by a GIS operation.

Limits: This is operational safety guidance, not legal advice; HIPAA applicability and requirements vary by entity, data, purpose, and current law. The cited 2017 CFR is historical, and no universal safe cell threshold is inferred.

Check: Have the data steward/privacy officer approve access and release criteria; document minimum fields and disclosure review; inspect output attributes, coordinates, legends, tables, and metadata for identifying detail.

Sources: [Untitled](https://govinfo.gov/content/pkg/CFR-2017-title45-vol1/pdf/CFR-2017-title45-vol1-sec164-514.pdf)

### crs-and-join-integrity

When: Before any distance/area calculation, buffer, overlay, spatial join, or export involving mixed or undocumented geometries.

Action: Inspect CRS metadata and coordinate ranges; distinguish assigning known CRS metadata from transforming coordinates (`set_crs` vs `to_crs`). Transform both datasets to a suitable local projected CRS for planar distance/area calculations, or use a geodesic/network method as appropriate. Validate geometries and choose the spatial predicate intentionally. For point-in-polygon, use an explicit `sjoin` predicate and join type; audit boundary points, one-to-many matches, unmatched points, and duplicate identifiers.

Limits: A projected CRS is not automatically suitable for every region or metric. GeoPandas operations are planar; they do not model road travel, elevation, or the third dimension. `within` vs `covered_by`/`intersects` changes boundary behavior. Repair invalid shapes only with a documented method and before/after checks.

Check: Check CRS equality after transformation, plausible coordinate bounds, geometry validity/empties, known control locations, and counts: for a one-area-per-facility assignment, each expected facility should have exactly one match unless documented boundary/overlap exceptions explain otherwise.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### choose-access-method

When: When requested output concerns healthcare access, spatial coverage, provider-to-population availability, or comparative geographic equity.

Action: Translate the question to a metric before coding. Use counts or point-to-boundary assignment for descriptive presence only; projected Euclidean distance/buffers for a stated proximity approximation; routable network travel time for mode/time-specific travel burden when a suitable network and impedance assumptions exist; and 2SFCA-family measures when both supply capacity and competing population demand are represented. For 2SFCA, explicitly choose provider capacity, population demand, catchment, travel impedance/decay, cross-border scope, and unit of analysis; report as potential spatial accessibility, not realized utilization.

Limits: Methods answer different constructs. Straight-line distance is not travel time; facilities are not necessarily open, accepting patients, affordable, or appropriately staffed. Fixed catchments and administrative borders can produce artifacts; distance decay and catchment size need contextual sensitivity analysis. Do not infer causality or individual access from area-level potential measures.

Check: Check provider/population input totals and capacity units, inspect travel-time matrix coverage and unreachable pairs, hand-calculate a tiny test case, and rerun plausible alternative mode, threshold, decay, boundary, and capacity assumptions. Compare rank/order and hotspot changes; describe instability rather than hide it.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/10.1186/1476-072x-11-50)

### auditable-python-pipeline

When: When building a repeatable healthcare GIS integration that reads heterogeneous sources, transforms geospatial data, joins records, or produces derived indicators.

Action: Use GeoPandas/Shapely/pyproj for vector workflows, pandas for tabular harmonization, and suitable raster/network libraries only as required. Pin and record environment versions; read explicit layers and columns; preserve stable source IDs; keep raw inputs immutable; use explicit CRS transforms, join predicates/types, and validated schemas; write intermediate/derived datasets with provenance and run parameters. For scale, filter columns/area early, use spatial indexes, and consider GeoParquet/GeoPackage/Parquet as suitable. Make transformation functions deterministic and log dropped, unmatched, duplicated, or invalid records rather than silently repairing or discarding them.

Limits: Library APIs and spatial-index predicates vary across versions/backends; check the deployed documentation and `valid_query_predicates`. Large-scale optimization must preserve equivalent results. Do not promise a specific CRS or toolchain without region/task details.

Check: Rerun on a representative subset and compare key sets/counts to a known baseline; assert stable identifiers, expected uniqueness/cardinality, no unexplained loss or duplication, valid geometries/CRS, and invariant totals where transformations should conserve them. Store parameters and package versions so an independent rerun reproduces the output.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### communicate-uncertainty

When: Whenever presenting GIS-derived healthcare counts, maps, catchments, distances, or access/equity comparisons to a decision-maker or broader audience.

Action: State what the indicator measures and does not measure, data source/vintage, study area, geography, time period, numerator/denominator/units, missingness, geocoding method, CRS/distance or travel impedance, capacity assumptions, and sensitivity results. Use labels and legends that distinguish potential spatial accessibility from utilization or care received. Show uncertainty and unmatched data; avoid false precision, causal language, and unprotected small-area detail.

Limits: A map cannot validate source data or methodology by appearance alone. Aggregate indicators mask within-area variation; rates can be unstable with small denominators. Reporting precision and suppression must follow governance and audience needs.

Check: Recompute a table/map summary from the final data and compare to reported values; inspect labels, units, classification and spatial extent; review an output map at target display size; perform an independent privacy and interpretation review.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://link.springer.com/10.1186/1476-072x-11-50), [Census Geocoder Documentation](https://census.gov/programs-surveys/geography/technical-documentation/complete-technical-documentation/census-geocoder.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance only: no runnable helper code was included and no executable checks were available in this build.
- No independently supplied reference suite was configured; the fresh baseline-vs-skill comparison was advisory and did not establish correctness or improvement.
- The sources support selected principles, not a jurisdiction-specific workflow, current legal compliance, a particular CRS, geocoder accuracy, or any future dataset. Confirm current local definitions, regulations, software versions, data governance, and domain assumptions.
- Network access, privacy release rules, service capacity definitions, areal interpolation, and healthcare classification require task-specific evidence and expert review.
