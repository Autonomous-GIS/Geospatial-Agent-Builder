# Python GIS for Hospital Capacity Indicators

## Purpose and scope

Use this skill to turn hospital/facility, capacity, population, boundary, and (when available) transport-network data into defensible descriptive indicators and maps. The request may concern **physical supply**, **population-normalized supply**, or **potential geographic access**—these are different questions. Do not silently choose one. Unless the caller provides context, state a bounded assumption and ask for or record: geography and reporting unit; reference date; facility inclusion; resource (e.g. inpatient, staffed, acute, ICU beds or workforce); resident population/denominator; intended interpretation; transport mode and catchment if access is requested.

Assume common Python tools (pandas, GeoPandas, Shapely, PyProj and optionally raster/network-routing packages). No country-specific definition is universal here. Follow jurisdictional source definitions and licensing/security constraints. Facility capacity alone does not measure occupancy, quality, staffing readiness (unless the numerator explicitly captures staffing), clinical performance, or realized care.

## Geographic service capacity before numeric indicators

**Hospital capacity is a geographically situated service resource, not a column that can always be assigned to the nearest polygon.** Define which population can realistically use which hospitals, and what resource is being provided, before aggregating capacity or dividing by residents.

1. **Specify service and resource:** Staffed and operational beds, installed beds, ICU capacity, specialty services and workforce are not interchangeable. Establish whether locations are actually open, eligible and usable in the reference period; an administrative facility address can differ from service access.
2. **Define the population geography:** Decide whether the question concerns inventory within a jurisdiction, regional supply per resident or potential care opportunity. Administrative location of a hospital does not necessarily describe the population it serves; include cross-border demand and eligible services when relevant.
3. **Choose the model to fit the construct:** Facility counts/totals for inventories; bed-to-population rates for crude area-level supply; travel-based service opportunities where barriers and routes matter; and 2SFCA-like competition when capacity must be shared among reachable populations.
4. **Derive parameters from place and use:** Select travel modes, catchments, network assumptions, time and geographic support from the actual decision and data quality. Vary plausible assumptions if no unique threshold is justified; do not choose a value simply to obtain a stronger pattern.
5. **Diagnose surprising geography:** Exceptional capacity rates could reflect tiny resident denominators, regional referral centers, duplicates, wrong bed definition or genuine concentration. Apparent border shortages can reflect ignored facilities or cross-border demand, not necessarily local lack of services.
6. **Interpret what is unobserved:** Resource totals alone cannot establish occupancy, staffing readiness if unmeasured, affordability, choice or realized patient outcomes.

**Decision record:** resource and eligibility, reference date, population universe/support, service market and borders, indicator rationale, assignment and competition model, uncertainty and possible geographic artifacts.

## Choose an indicator that answers the question

- **Facility inventory / total capacity:** report counts and capacity by facility/resource. Use for inventory or total regional supply; totals are sensitive to boundary and inclusion rules and do not account for population or access.
- **Capacity rate:** `capacity / population * scale`, with an explicitly stated scale such as 1,000 or 10,000 residents. This is appropriate for crude comparisons when numerator and denominator have compatible geography, dates, and definitions. Preserve both numerator and denominator. State that the result is capacity per resident, not a resident's actual access or likelihood of admission.
- **Proximity:** nearest-facility straight-line distance is a limited screening measure where no network is available. Label it straight-line distance; it ignores routes, barriers, travel mode and facility capacity. Use network travel time/distance where these matter.
- **Potential spatial accessibility:** use a provider-and-population method when residents can use facilities beyond their home administrative area, or the question concerns reachable supply. A transparent baseline is two-step floating catchment area (2SFCA): for each facility, divide its capacity by demand population within its defined catchment; for each population origin, sum the provider-to-population ratios of facilities within its catchment. Specify travel impedance, mode, thresholds, origin representation, demand, capacity type and units. Distance-decay or multi-mode variants are appropriate only if parameters/behavior and data justify them. Such indices measure modeled potential access, not realized use, affordability, quality, or patient choice.

Do not call all of these “hospital capacity” without qualification. Do not mix beds of different care types or workforce into a composite unless the task defines and justifies the conversion/weighting. In particular, “beds” may mean beds installed, licensed, available, staffed, occupied, acute, long-term, or ICU. Check metadata rather than infer from a field name. World Bank/WHO bed-density metadata, for example, define included beds broadly across inpatient facilities and warn that definitions can vary; other sources may apply different inclusion and availability criteria, so do not assume one source's measure matches another.

## A reliable workflow

1. **Define the geographic service market and indicator.** Establish which people can use which active services, the actual resource meaning and date, cross-border provider/demand relationships, and whether the question is jurisdictional inventory, population-normalized supply or reachable opportunity. Then document numerator, denominator, geographic support, reporting units and the chosen measurement model. If information is missing, calculate only what the available evidence supports and flag the gap.
2. **Audit and harmonize inputs before spatial analysis.** Retain stable source IDs. Check duplicates, missing or negative capacity, unit conversions, plausible values, facility type/status, coordinate validity, population missingness, time coverage, boundary IDs, and source definitions. Treat unknown values as unknown—not zero. Do not infer unavailable capacity from hospital size. Align dates or disclose mismatches. Keep source totals for reconciliation.
3. **Check CRS and geometries.** Confirm each layer's CRS from metadata; never assign a CRS merely to make coordinates look plausible. Reproject both layers consistently for planar spatial operations. GeoPandas geometry operations are planar: use an appropriate local projected CRS for local distance/area, and geodesic or network methods where the extent/projection makes that unsuitable. Do not interpret degrees as metres, area, or travel time. Validate/fix geometries cautiously and record any repair.
4. **Choose spatial assignment deliberately.** For an administrative inventory, assign each facility once to the intended area, review unmatched and boundary facilities, and document the predicate/tie-break. `intersects` can match a point on a shared boundary to multiple polygons, so do not sum a many-to-many join without resolving duplicates. A facility's administrative location does not prove it serves only that area's residents. If allocating population or source-zone totals to finer units, use a defensible population-weighted or other stated areal interpolation, not an unexamined area split; disclose the within-zone assumptions.
5. **Calculate and retain enough to audit.** Preserve facility records, area numerator totals, population denominator, indicator value, definitions, dates, CRS, method parameters, software versions and exclusions. Use stable keys for joins. When reporting ratios, explicitly handle zero/unknown denominators (undefined/NA, not infinity or an invented zero). For access, retain the origin-destination impedance table or reproducible routing parameters, catchment membership and facility/demand inputs where feasible.
6. **Map and communicate carefully.** Map the indicator at the level it represents. Choropleths of rates can be unstable in low-population areas; show population and raw capacity or flag small denominators. Avoid implying high supply is high-quality service. Distinguish no facility, zero capacity, missing data, and unserved/unrouted locations. Describe suppression/privacy constraints before publishing precise facility locations or sensitive capacity.

## Implementation patterns

For a table of already harmonized area-level values, use the tested helper `hospital_capacity.py` beside this file (`capacity_rate`). It returns missing/undefined for unknown or zero population, rejects negative/infinite values and requires aligned pandas indexes. Example:

```python
from hospital_capacity import capacity_rate

df["capacity_per_1000"] = capacity_rate(
    df["capacity"], df["population"], scale=1000
)
```

The helper is deliberately limited to arithmetic; it does not validate that input definitions, geographic assignment, dates, or population scope are substantively compatible. It was exercised against self-authored arithmetic, missingness, zero-denominator, scale, index-alignment and invalid-value cases during this build; it has not been externally benchmarked.

Example input preparation (adapt the predicate and boundary policy to the data):

```python
import geopandas as gpd

areas = gpd.read_file("areas.gpkg")
facilities = gpd.read_file("facilities.gpkg")
assert areas.crs is not None and facilities.crs is not None
facilities = facilities.to_crs(areas.crs)
# Choose a deliberate predicate. Inspect duplicates/unmatched rows before summing.
joined = gpd.sjoin(facilities, areas[["area_id", "geometry"]],
                   how="left", predicate="within")
# Do NOT assume this is one-to-one: check facility IDs and null/multiple matches,
# then apply a documented boundary assignment policy before groupby/sum.
```

This is an implementation sketch, not a complete ETL: it assumes valid point geometries, a known CRS and a suitable join predicate. `within` excludes points exactly on polygon boundaries; changing to `intersects` may yield multiple matches. Resolve this rather than silently duplicating capacity. Verify the installed GeoPandas API/version and supported predicates.

For 2SFCA, build an explicit origin–facility impedance table from a routing engine/network (or clearly labeled straight-line proxy), then implement the two sums using documented catchments/decay weights. Check units and edge cases before aggregation. Do not present pseudocode as route calculation: routing, mode, network completeness, barriers, service hours and capacity values require separate evidence. For raster population, use a consistent population surface and study mask; verify raster CRS, resolution, nodata, alignment, and that zonal sums reconcile to a known total.

### Geographic capacity interpretation and recovery

Map extreme capacity-to-population ratios with source bed definitions, eligible hospitals, actual population and neighboring service markets. A large ratio around a regional referral hospital may not imply unusually good access for local residents because the facility can serve a far larger catchment. A zero facility count inside a small jurisdiction may not imply no reachable care when suitable hospitals are immediately across its border. Trace ambiguous facilities to operational sites, investigate duplicate reporting and account for cross-border demand before interpreting disparities. If the question concerns resident access, test a plausible route/catchment or supply-competition alternative rather than treating point-in-polygon inventory as the final result.

## Validation: tests that can catch plausible-looking errors

- **Definition and units:** verify one capacity concept, a common date/scope, population unit and rate scale. Manually recompute a few rows (e.g. 20 beds / 10,000 people = 2 beds per 1,000). Confirm changing the scale changes the value by that factor only.
- **Record integrity:** compare input/output facility row counts and unique IDs; report duplicate, unmatched, boundary-ambiguous, missing, and excluded records. Ensure every eligible facility is counted once in area inventories and that assigned capacity totals reconcile to eligible source totals (within explicitly explained exclusions).
- **Geospatial integrity:** confirm CRS and axis/unit assumptions; inspect representative locations and borders on a map; compare a few known distances/areas with independent calculation. Check geometries and transformed extents for implausible locations.
- **Numerical integrity:** rates should be finite and nonnegative when inputs are valid and denominator positive; a zero population yields NA/undefined, not infinity. Test no-capacity and missing-capacity cases separately. Verify joined rows have expected cardinality and area IDs remain unique.
- **Access integrity:** inspect routes and OD units for representative urban, rural, edge and unreachable locations; confirm threshold inclusivity and facility/population coverage; test a simple synthetic case by hand (one facility of capacity 10, demand 100 in catchment gives provider-to-population ratio 0.1; an origin in its catchment receives that contribution under basic 2SFCA). Vary plausible catchments/decay and report whether results or rankings change materially. Unreachable is not automatically zero access if routing coverage is missing.
- **Map/output integrity:** compare mapped values to the analytic table, label units and time period, show missing/zero distinctly, and record classification choices. Preserve method parameters and software/data versions so a future run can reproduce the result.

## Common failure modes and interpretation

- **Incompatible definitions or years:** numbers may be numerically comparable but not substantively comparable. Report original definitions and temporal mismatch; do not harmonize by relabeling.
- **Area supply mistaken for resident access:** assigning facilities to home districts and dividing by district population ignores cross-boundary use. Use access methods or state this limitation.
- **Wrong CRS/units:** longitude-latitude distances, wrong CRS assignment, or planar measurements over an unsuitable extent can corrupt buffers, area and nearest-neighbor results. Stop and correct; do not patch values afterward.
- **Boundary multiplicity or silent row loss:** ambiguous point-on-border matches, `inner`-join omissions, and duplicate facility IDs inflate/deflate totals. Audit join cardinality, use left joins when auditing unmatched entities, and resolve intentionally.
- **Denominator and missingness mistakes:** zero population, unknown capacity, nodata, and genuine zero are distinct. Do not replace missing with zero or divide by zero.
- **False precision and overclaiming:** modeled catchment outputs depend on choices and available networks; capacity ratios do not describe occupancy, staffing, readiness, equitable care, or clinical outcomes. Report assumptions and sensitivity rather than presenting an index as observed fact.

## Expected deliverable

Produce a reproducible table/map with a clearly named indicator, units, geography, date, numerator/denominator definitions, source notes, method and CRS, exclusions/missingness, and validation results. Preserve underlying totals and data lineage. If key inputs are incomplete, provide the descriptive result that remains supportable, label it accordingly, and specify what additional information would be needed for a stronger access or capacity claim.

## Evidence notes

- World Bank/WHO indicator metadata: [Hospital beds (per 1,000 people)](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS). Its definition and comparability cautions illustrate why each source's inclusion rules matter; it is not a universal definition for all tasks.
- GeoPandas API: [`GeoDataFrame.sjoin`](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html). The accessed documentation is a development-version page; verify details against the installed release. It explicitly notes planar operations.
- Bauer & Groneberg (2016), [FCA method and variable distance decay](https://doi.org/10.1371/journal.pone.0159148). Supports treating spatial accessibility as a distinct, assumption-dependent potential-access measure; the study's enhanced method is not prescribed universally.

These materials support the recorded rules, not every jurisdiction's definitions or every implementation. No independent benchmark or external case study of a finished indicator has been run as part of this skill build.

## Decision rules and supporting evidence

### choose_indicator_and_rate

When: The request asks for comparable area-level capacity or bed density rather than proximity; facility counts and population denominator are aligned in time, geography, and definition.

Action: First establish whether the geographic question concerns beds located in an administrative area or residents' realistically available care across a service market. If a crude geographic supply rate is appropriate, define the precise resource and eligibility, align population denominator, region and dates, then compute capacity / population with a declared scale. Keep counts and population and label the rate as administrative potential supply, not reachable/realized care.

Limits: Do not equate installed beds with beds staffed and immediately available; do not combine ICU, acute, long-term, or workforce capacity without an explicit compatible model. Cross-area aggregation changes meaning if residents use facilities elsewhere.

Check: Reconcile facility totals to source records, validate units and dates, inspect the numerator/denominator metadata, independently recompute selected rates, and flag zero or missing populations rather than dividing by them.

Sources: [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS), [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS)

### boundary_aggregation

When: Facility capacity must be reported by administrative area and facility coordinates plus boundaries are available.

Action: Choose and state an assignment rule. For administrative ownership, spatially assign each facility once using a deliberate boundary predicate and stable tie-break; audit unmatched/ambiguous facilities. For resident access/supply, prefer origin-based accessibility rather than pretending every facility serves only the area containing its point. If allocating polygon totals, use defensible population/area weights and report this as modeled allocation.

Limits: A point-in-polygon count is not a resident catchment model; a point on shared borders may match multiple polygons with intersects. Areal interpolation assumes a within-source-zone distribution pattern. Never silently drop unmatched facilities or duplicate capacity.

Check: Assert one record per facility after assignment, separately review unmatched and multiple matches, compare assigned totals against source totals, and map a sample of borderline facilities against boundaries.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

### accessibility_vs_density

When: The question asks how much capacity residents can potentially reach, or area rates misrepresent cross-boundary use/remote catchments, and population origins, facility supply, and travel impedance are available.

Action: Use explicit network travel time/distance if possible. For a transparent 2SFCA baseline, compute each facility's capacity divided by population within its facility catchment, then sum those facility supply-to-demand ratios for each population origin within its catchment. Define catchment impedance, mode, origin/destination representation, capacity unit and demand population; examine enhanced decay or multi-mode variants only when behavior/data justify them.

Limits: Output is modeled potential spatial access, not realized care, patient choice, affordability, quality, or emergency response. Results are sensitive to catchment size, travel mode, network coverage, demand allocation, facility capacity and distance-decay specification; simple PPR/rates are not substitutes for access.

Check: Check OD travel-time units, mode and missing routes; hand-check routes and catchment inclusion for test locations; ensure no facility or population rows are lost; test sensitivity to plausible catchments/decay and report ranking/metric changes.

Sources: [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148), [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148), [Measuring Spatial Accessibility of Health Care Providers – Introduction of a Variable Distance Decay Function within the Floating Catchment Area (FCA) Method](https://doi.org/10.1371/journal.pone.0159148)

### validate_input_compatibility

When: Before comparing or mapping hospital capacity using multiple facility, denominator, boundary or population sources, especially when definitions, dates or coverage may differ.

Action: Create a data dictionary for capacity concept/unit, facility inclusion, source date, population year, geography and coordinate provenance. Test unique facility IDs, duplicates, missing/negative capacities, plausible ranges, geometry validity/CRS, spatial coverage, unmatched facilities and denominator completeness. Preserve unknown separately from zero; align time and scope or disclose mismatch.

Limits: Do not claim cross-region comparability just because units match. Missingness and inconsistent definitions can remain important limitations even after cleaning; do not impute capacity without a documented model.

Check: Report input/output row counts, duplicate and missingness audits, time coverage, facility and population totals, CRS checks, unmatched records, and any source reconciliation; make unresolved caveats visible alongside results.

Sources: [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS), [Glossary | DataBank](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SH.MED.BEDS.ZS)

### spatial_units_and_output_checks

When: A Python GIS workflow performs area, distance, buffers, spatial assignment, raster aggregation or routing for a capacity indicator.

Action: Keep source CRS metadata intact; use an appropriate projected CRS for planar distance/area or geodesic/network routing for large/long-distance contexts. Reproject both layers deliberately before geometry operations, verify coordinate units, use stable IDs and explicit join predicates, and retain raw plus derived outputs and parameters.

Limits: GeoPandas/Shapely planar geometry does not account for Earth's curvature or Z; a projected CRS is only appropriate within its area of use. Straight-line distance is not travel time and network routes reflect network/mode assumptions. No universal CRS or catchment threshold exists.

Check: Assert CRS present and expected units, inspect extents after reprojection, test known distances/areas, check spatial-join cardinality and output key uniqueness, and verify outputs are finite and rates have declared units.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.sjoin.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The executable helper only computes tabular capacity rates; complete spatial joins, areal interpolation, routing and 2SFCA workflows are guidance, not tested implementations.
- All executable check cases were self-authored arithmetic/edge cases; no independently supplied reference suite, benchmark dataset, or external review was available.
- No jurisdiction-specific hospital capacity definition or standard is assumed; users must inspect local/source metadata and verify comparability.
- GeoPandas documentation inspected was a development-version API page; verify behavior against the installed software version.
- Evidence supports selected concepts and examples, but does not prove semantic correctness across all hospital systems or geographies.
