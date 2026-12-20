---
name: healthcare-gis-integration
description: Reusable guidance for integrating healthcare and geographic data with Python, including privacy-aware geocoding, spatial joins, access analysis, validation, and interoperable outputs.
---

# Healthcare GIS Integration

## Purpose

Use this skill to design, implement, review, or explain Python workflows that combine healthcare data with geographic data. Typical tasks include mapping facilities, assigning records to areas, estimating service coverage, joining population and health indicators, and preparing spatial outputs for analysis or reporting.

Healthcare location data can be sensitive. Treat privacy, purpose limitation, data quality, and statistical validity as core requirements—not as optional steps after analysis.

## When to use this skill

Apply this guidance when a task involves one or more of the following:

- Healthcare facilities, providers, patients, encounters, services, or claims linked to geography.
- Addresses, coordinates, administrative boundaries, census geographies, or travel networks.
- Spatially assigning records to regions or estimating geographic access to care.
- Combining health outcomes with population, socioeconomic, environmental, or transportation data.
- Preparing privacy-aware maps, spatial datasets, or reproducible analytic outputs.

Clarify the task before analysis if the requested geographic unit, population, time period, or meaning of “access,” “coverage,” or “nearby” is ambiguous.

## Core principles

1. **Define the analytic question before choosing a spatial method.** A proximity measure is not necessarily a measure of access; a map is not evidence of causation.
2. **Protect sensitive data throughout the workflow.** Minimize data, limit access, avoid unnecessary exports, and do not send identifiable health data or addresses to unapproved external services.
3. **Make coordinate reference systems explicit.** Never assume coordinates are in longitude/latitude or that distance calculations in a geographic CRS are meaningful.
4. **Preserve provenance and time.** Record source, version, extraction date, geographic vintage, and relevant clinical or service dates.
5. **Keep denominators and units clear.** Rates, counts, populations, time windows, and distance units must be explicit.
6. **Validate each transformation.** Check data types, coordinate ranges, match rates, geometry validity, units, and expected totals.
7. **Communicate uncertainty and limitations.** Geocoding precision, boundary changes, incomplete provider data, and travel assumptions can materially affect results.

## Key concepts

### Healthcare data and geography

Healthcare datasets may contain:

- **Organizations and facilities:** health systems, hospitals, clinics, pharmacies, laboratories.
- **People and events:** patients, encounters, claims, prescriptions, referrals, or service use.
- **Provider and service attributes:** specialty, capacity, operating hours, service type, and eligibility.
- **Geographic attributes:** address, coordinates, county, postal code, census tract, or a coded location reference.
- **Time attributes:** effective dates, service dates, reporting periods, and data refresh dates.

A patient’s residence, an encounter location, and a facility’s operating location are different concepts. Do not treat them as interchangeable. Establish which location is relevant to the question.

### Common interoperability context

Use standards as appropriate to the source and project; do not assume that a standard guarantees complete or correct location data.

- **FHIR:** Resources such as `Location`, `Organization`, `Patient`, and `Encounter` may contribute location or service context. FHIR geographic fields and relationships vary by implementation.
- **OMOP CDM:** Tables such as `LOCATION` and `CARE_SITE`, along with person location references, may support geographic linkage. Verify the implementation’s mappings and location history.
- **HL7 v2 and claims data:** Address and facility fields often require local mapping, code-set interpretation, and careful handling of missing or inconsistent values.

For any source, document the source field, target field, transformation, and interpretation. Never infer clinical meaning solely from a field name.

### Geographic representations

- **Point:** A coordinate or geocoded location. It may represent a facility entrance, rooftop, parcel, postal centroid, or an intentionally generalized location.
- **Polygon:** A boundary such as a county, tract, service area, or administrative region.
- **Raster:** A gridded surface such as population density, environmental exposure, or travel-time values.
- **Network:** Routable roads or transit links used to estimate travel distance or time.

Common geographic units include counties, census tracts, block groups, postal codes, and health-service regions. A postal code is not necessarily a stable or official polygon. In the United States, ZIP Codes are postal delivery constructs; Census ZIP Code Tabulation Areas (ZCTAs) are approximations and are not interchangeable with ZIP Codes.

## Recommended workflow

### 1. Specify the question and estimand

Before coding, write down:

- Target population and exclusions.
- Healthcare service or outcome being studied.
- Relevant date or time window.
- Geographic unit and its vintage.
- Definition of proximity, access, coverage, or rate.
- Intended use: exploratory analysis, operational planning, reporting, or public release.
- Required precision and acceptable uncertainty.

Examples of distinct questions:

- “How many clinics fall within each county?” is a facility-count question.
- “What share of residents live within 30 minutes of a clinic?” is a population access question requiring a population surface and a travel-time method.
- “How many patients used each facility?” is a utilization question and may involve sensitive individual-level data.

### 2. Inventory and profile the data

For each source, record:

- Owner, source system, extraction date, version, and permitted use.
- Row grain: one row per facility, person, encounter, claim, or geography.
- Key fields, identifier semantics, missingness, duplicates, and code sets.
- Date fields and time zones where relevant.
- Coordinate reference system (CRS), coordinate order, and geographic vintage.
- Whether data contains direct or indirect identifiers.

Do not assume one row equals one person or one event until the source grain is confirmed.

### 3. Apply privacy and security controls

- Use the minimum data necessary for the task.
- Keep identifiable data in approved environments with access controls and auditability.
- Avoid putting names, addresses, medical record numbers, or patient-level coordinates in logs, notebook outputs, filenames, temporary files, or map popups.
- Do not submit protected or otherwise sensitive addresses to public geocoding APIs unless explicitly approved under applicable agreements and policy.
- Remove direct identifiers from analysis outputs when they are not necessary.
- Assess re-identification risk before publishing small-area counts, maps, or coordinates. Suppression, aggregation, noise, or other disclosure controls may be required.
- Do not treat aggregation alone as proof of privacy. Small populations, rare conditions, overlapping releases, and precise locations can enable re-identification.
- Follow applicable organizational policy, agreements, and law. This skill is technical guidance, not legal advice.

### 4. Normalize identifiers, addresses, dates, and categories

- Trim whitespace and normalize casing where appropriate.
- Preserve original values in separate fields when changing source values.
- Standardize date parsing and define the time zone for timestamps.
- Normalize categorical fields through documented lookup tables.
- Deduplicate according to a stated rule; do not remove duplicates solely because rows look similar.
- Use stable source identifiers when available, while recognizing that identifiers may be reused or changed.

Address normalization should not silently alter meaning. Keep geocoding input, standardized address, match result, match score, and location precision as separate fields where permitted.

### 5. Geocode or validate coordinates

Choose a geocoding source suitable for the data’s sensitivity and the required precision. Record provider, version/date, method, and match quality.

- Prefer authoritative facility coordinates when available and verified.
- Treat geocoded addresses as estimates, not ground truth.
- Track match type and precision (for example, rooftop, parcel, street, postal centroid, or unmatched).
- Check whether returned coordinates are in longitude/latitude order and are within plausible ranges.
- Do not present generalized or centroid locations as exact facility entrances.
- For patient data, avoid retaining or exposing precise coordinates unless justified and authorized. Consider aggregation or controlled analysis inside a secure environment.

### 6. Choose the correct spatial method

Use methods that match the question:

- **Point-in-polygon join:** Assign points to administrative or statistical areas.
- **Attribute join:** Join tables on a stable geographic code. Check code vintage and leading zeros.
- **Nearest-facility analysis:** Find the nearest facility by straight-line distance or network travel cost. State which.
- **Buffer analysis:** Estimate areas within a specified distance. Use a suitable projected CRS or geodesic method.
- **Network service area:** Estimate reachable locations using roads, transit, travel time, or barriers. Document speed, mode, and routing assumptions.
- **Area-weighted allocation:** Transfer counts or population between overlapping zones when appropriate, while stating assumptions.
- **Raster zonal statistics:** Summarize a gridded surface within polygons; account for cell size, NoData, and area weighting where needed.
- **Rate calculation:** Divide events by an appropriate population or exposure denominator. Use consistent geographic units and time periods.

Do not use straight-line distance as a substitute for travel time without explicitly justifying that approximation. Distance alone does not represent capacity, eligibility, operating hours, affordability, language access, or appointment availability.

### 7. Integrate and analyze

- Preserve source keys and add explicit match indicators.
- Measure unmatched and multiply matched records.
- Resolve conflicting records with documented precedence rules.
- Keep numerators and denominators separate until calculations are validated.
- Align time periods and geographic vintages before calculating rates or comparing areas.
- Use appropriate statistical methods for spatial dependence and small counts. Do not rank areas by unstable rates without uncertainty or reliability considerations.
- Avoid ecological interpretation: area-level associations do not establish individual-level relationships.

### 8. Produce controlled outputs

Choose output formats based on the audience and sensitivity:

- **GeoPackage** is often suitable for local vector data with multiple layers.
- **GeoParquet** can support columnar geospatial workflows when the toolchain is compatible.
- **GeoJSON** is convenient for web exchange but may be large and can expose precise coordinates.
- **CSV** can store attributes but does not preserve spatial geometry unless coordinates are included; consider privacy before including them.
- Maps and dashboards should avoid exposing row-level sensitive information, precise patient locations, or revealing filters and tooltips.

Include metadata describing source, CRS, geographic vintage, date range, units, transformations, and privacy treatment.

## Python implementation guidance

Common tools include:

- `pandas` for tabular transformation and validation.
- `geopandas` and `shapely` for vector geometry and spatial joins.
- `pyproj` for CRS-aware transformations and geodesic calculations.
- `rasterio` for raster data.
- `networkx` or a routing service/library for network analysis, subject to data and policy constraints.
- `duckdb` with spatial extensions or spatial databases for larger datasets.
- `sqlalchemy` and database-native spatial functions for controlled database workflows.

Pin package versions for reproducibility. Confirm that the installed GeoPandas/Shapely versions support the methods used; APIs and spatial-index behavior may differ across versions.

### Example: validate coordinates, project, and assign points to polygons

The example assumes `facilities` contains `longitude` and `latitude` in WGS84 decimal degrees, and `areas` contains polygon geometries. Replace field names and CRS choices with those appropriate to the source and region.

```python
import geopandas as gpd
import pandas as pd

# Preserve source rows and identifiers so unmatched records can be audited.
fac = facilities.copy()

fac["longitude"] = pd.to_numeric(fac["longitude"], errors="coerce")
fac["latitude"] = pd.to_numeric(fac["latitude"], errors="coerce")

valid_xy = (
    fac["longitude"].between(-180, 180)
    & fac["latitude"].between(-90, 90)
    & fac["longitude"].notna()
    & fac["latitude"].notna()
)

fac_valid = fac.loc[valid_xy].copy()

# Coordinates are x=longitude, y=latitude for geographic CRS.
fac_gdf = gpd.GeoDataFrame(
    fac_valid,
    geometry=gpd.points_from_xy(
        fac_valid["longitude"],
        fac_valid["latitude"],
    ),
    crs="EPSG:4326",
)

areas_gdf = areas.copy()
if areas_gdf.crs is None:
    raise ValueError("Area polygons have no CRS; establish the source CRS first.")

# Transform points to the polygons' CRS. This is appropriate for spatial
# matching; choose a separate suitable projected CRS for distance/area work.
fac_for_join = fac_gdf.to_crs(areas_gdf.crs)

joined = gpd.sjoin(
    fac_for_join,
    areas_gdf[["area_id", "geometry"]],
    how="left",
    predicate="within",
)

# Audit the result. Boundary points may require a documented alternative
# predicate such as "intersects" or a separate boundary-resolution rule.
unmatched = joined["area_id"].isna()
match_summary = {
    "input_rows": len(facilities),
    "invalid_coordinate_rows": int((~valid_xy).sum()),
    "valid_coordinate_rows": len(fac_gdf),
    "unmatched_valid_rows": int(unmatched.sum()),
    "multiply_matched_rows": int(joined.duplicated(
        subset=["source_id"], keep=False
    ).sum()) if "source_id" in joined.columns else None,
}
print(match_summary)
```

Important checks:

- Confirm `longitude` and `latitude` really are in that order and in degrees.
- Resolve duplicate polygon matches and boundary cases rather than arbitrarily keeping the first result.
- Use an appropriate identifier in duplicate checks; do not assume a source ID is unique without testing.
- The chosen point-in-polygon predicate affects boundary behavior.
- A missing CRS must be resolved from source documentation; assigning a CRS is not the same as transforming coordinates.

### Example: aggregate counts and compute a rate safely

```python
# One row per event is assumed here. Confirm this grain before using.
counts = events.groupby("area_id", dropna=False).size().rename("event_count")

# The denominator must represent the relevant population, time period,
# geography, and eligibility definition.
result = population[["area_id", "population"]].merge(
    counts.reset_index(),
    on="area_id",
    how="left",
    validate="one_to_one",
)

result["event_count"] = result["event_count"].fillna(0)
result["rate_per_10000"] = pd.NA

valid_denominator = result["population"].gt(0)
result.loc[valid_denominator, "rate_per_10000"] = (
    result.loc[valid_denominator, "event_count"]
    / result.loc[valid_denominator, "population"]
    * 10_000
)
```

Before interpreting this rate, verify that events and population refer to compatible time periods, geography, and population definitions. A zero-event area is different from an area with missing event data.

## CRS and measurement guidance

- EPSG:4326 coordinates are angular degrees. Do not calculate planar distances or areas directly in degrees.
- For local distance or area analysis, choose a suitable projected CRS for the study region and the measurement being made.
- Equal-area projections are generally preferable for area comparisons; local conformal projections may be suitable for some distance analyses. No single projection is best for every purpose.
- For large regions or global analysis, use geodesic methods or carefully chosen regional projections.
- Record the CRS of every input and output. Reproject with `to_crs`; use `set_crs` only to assign a known but missing CRS, not to convert coordinates.
- Confirm measurement units after projection. A CRS may use feet, metres, or another unit.

## Common errors and how to prevent them

| Error | Why it matters | Prevention or correction |
|---|---|---|
| Treating latitude/longitude as projected coordinates | Produces invalid distances, buffers, or areas | Inspect CRS and coordinate ranges; transform to an appropriate projected CRS or use geodesic methods |
| Swapping latitude and longitude | Places points in the wrong location | Confirm source schema; validate sample locations on a map and check coordinate ranges |
| Using `set_crs` instead of `to_crs` | Labels coordinates without transforming them | Use `set_crs` only when the coordinate system is known but absent; use `to_crs` for transformation |
| Assuming postal codes are polygons or stable boundaries | Can create incorrect assignments and comparisons | Use an appropriate authoritative geography and document vintage and limitations |
| Ignoring geographic vintage | Boundaries and codes can change over time | Align data to a common vintage or document a defensible crosswalk |
| Treating every geocode as exact | Misstates spatial precision and can create privacy risk | Preserve match quality and precision; report limitations and generalize when needed |
| Using straight-line distance as travel time | Ignores roads, barriers, mode, and congestion | Use network or travel-time analysis when the question requires it |
| Joining only on names or partial addresses | Creates false or ambiguous matches | Use stable identifiers where possible; audit fuzzy matches and duplicates |
| Filling all missing counts with zero | Confuses missing coverage with observed zero events | Distinguish absent data, unmatched records, and true zero counts |
| Dividing counts by an incompatible denominator | Produces misleading rates | Align population definition, geography, and time period; validate units |
| Publishing exact patient points or small-area counts | Can reveal individuals or sensitive patterns | Apply approved disclosure controls and review map layers, popups, and downloads |
| Ignoring duplicate spatial matches | Inflates counts or assigns records to multiple areas | Audit join multiplicity and define boundary handling |
| Assuming a spatial join is one-to-one | Many-to-many results may duplicate rows | Check keys and row counts before and after each join |
| Reporting only point estimates for sparse data | Small counts can be highly unstable | Consider uncertainty intervals, suppression, pooling, or reliability adjustment |

## Verification and quality assurance

At minimum, verify the following before accepting results.

### Input checks

- Required fields are present and have expected types.
- Identifiers are unique at the expected grain, or duplicates are understood.
- Dates parse correctly and fall within the intended period.
- Coordinates are numeric, finite, plausible, and in the documented order.
- All spatial layers have a known CRS and compatible geometry types.
- Missingness and invalid records are counted and reported.

### Transformation checks

- Row counts and distinct-key counts are compared before and after joins.
- Match rates are reported by source, geography, and relevant quality category.
- Spatial joins are checked for unmatched and multiply matched records.
- Coordinate transformations are checked against known locations.
- Geometry validity is checked; repairs are documented and their impact measured.
- Counts are reconciled to trusted source totals where possible.
- Aggregated numerators and denominators reconcile to the expected input totals.

### Analytical checks

- Units, denominators, dates, and geographic vintages are consistent.
- Distance and area units match the reported units.
- Results are tested on a small, manually inspectable sample.
- Sensitivity to geocoding quality, geographic unit, time window, or travel assumptions is assessed when material.
- Rates and small counts are reviewed for instability and disclosure risk.
- Maps are checked for misplaced coordinates, unexpected clustering, missing areas, and misleading class breaks.

### Output checks

- Output opens successfully in an independent reader or GIS tool.
- CRS, geometry, row counts, and key fields survive export and reload.
- No prohibited identifiers, sensitive coordinates, or debug fields are present.
- Metadata and limitations accompany the output.
- Code, configuration, and dependency versions are retained as permitted.

## Expected outcomes

A well-executed workflow should produce:

- A documented, reproducible link between healthcare records and geographic units.
- Explicit counts of invalid, unmatched, and ambiguous records.
- Analytic outputs whose units, denominators, time periods, and geographic vintage are clear.
- Privacy-aware maps or datasets that do not claim more precision than the data supports.
- Evidence that joins, aggregations, and exported results passed defined validation checks.
- A concise record of assumptions, data limitations, and methods needed to interpret or reproduce the result.

## Assumptions to surface

State or resolve these assumptions rather than leaving them implicit:

- What each row represents and whether identifiers are stable.
- Whether locations refer to residence, service delivery, billing, or another concept.
- Whether coordinates are precise, generalized, geocoded, or facility-reported.
- Which geography and vintage define the analysis.
- Whether service availability means presence, capacity, eligibility, or actual access.
- Whether a distance is straight-line, road-network, transit, or travel time.
- Whether missing records indicate zero activity, unavailable data, or failed matching.
- Whether the intended output is sufficiently aggregated and approved for its audience.

## Final checklist

Before delivering a healthcare GIS result, confirm:

- [ ] The question, population, time period, and geography are defined.
- [ ] Privacy and data-use requirements are followed.
- [ ] CRS, coordinate order, units, and geographic vintage are documented.
- [ ] Join keys and spatial-match behavior are validated.
- [ ] Missing, invalid, and duplicate records are accounted for.
- [ ] Numerators and denominators are compatible and reconciled.
- [ ] The method matches the intended meaning of access or coverage.
- [ ] Disclosure risk and location precision have been reviewed.
- [ ] Outputs include provenance, assumptions, limitations, and validation evidence.