# Python GIS Skill: Healthcare Facility Data Preparation

## Purpose

Prepare reliable, documented, analysis-ready geospatial data about healthcare facilities using Python. This skill covers intake, standardization, geocoding, geometry validation, deduplication, spatial enrichment, export, and quality assurance.

Use it for datasets of hospitals, clinics, pharmacies, urgent care centers, long-term care facilities, behavioral health sites, and other healthcare locations. Adapt the workflow to the source data and intended analysis; do not assume that facilities with similar labels provide the same services.

## Operating Principles

1. **Preserve source information.** Keep an immutable copy of inputs and retain original values when standardizing fields.
2. **Make uncertainty visible.** Record geocoding method, match quality, review status, and unresolved issues rather than presenting uncertain locations as precise.
3. **Respect time.** Facility status, services, and addresses can change. Capture source dates and effective dates where available.
4. **Separate facilities from organizations.** One organization may operate several sites, and one site may house several organizations or services.
5. **Use appropriate coordinate systems.** Coordinate reference systems (CRS) affect distance, area, and spatial joins.
6. **Protect sensitive information.** Facility data may be public, but linked records can still be sensitive. Do not expose patient-level data or send sensitive locations or attributes to external services without authorization.
7. **Document every transformation.** A result should be reproducible and traceable to its source.

## When to Use This Skill

Apply this workflow when asked to:

- Combine healthcare facility datasets from different providers.
- Clean facility names, addresses, categories, or status fields.
- Geocode facility addresses or assess existing coordinates.
- Detect duplicate or co-located records.
- Assign facilities to administrative or statistical areas.
- Prepare facility layers for mapping, accessibility analysis, or reporting.
- Export cleaned geospatial data to GeoPackage, GeoParquet, or tabular formats.

Do not treat this workflow alone as validation of licensing, operating status, clinical capability, or service availability. Those claims require authoritative sources and appropriate dates.

## Core Concepts

### Facility identity and granularity

A record may represent a building, an organization, a campus, a department, a service line, or a licensed facility. Determine what each input row represents before deduplicating or joining datasets.

Prefer a stable source identifier when available. Names and addresses are not reliable unique identifiers by themselves.

Useful identity fields include:

- `source_id`: identifier assigned by the source.
- `organization_id`: parent organization, if known.
- `facility_name`: display name.
- `facility_type`: normalized broad category.
- `source_name`: name as supplied by the source.
- `source_address`: address as supplied by the source.

Keep source identifiers and source-specific identifiers separate from newly assigned internal identifiers.

### Facility type and service

Do not collapse distinct facility types unless the intended use supports it. A hospital, outpatient clinic, pharmacy, nursing facility, and behavioral health site may have different definitions, eligibility rules, and service scopes.

Use a documented crosswalk when harmonizing categories. Preserve the original category alongside the normalized category, and use an explicit value such as `unknown` rather than inferring a type from a name alone.

### Address and location

An address may refer to a mailing office, parcel, campus entrance, building, or approximate point. A geocoded point is not necessarily a facility entrance or the location where care is delivered.

Keep separate fields for:

- Original address.
- Standardized address, if created.
- Geocoded address or match text, if returned.
- Geocoding provider and date.
- Match score or confidence, if available.
- Review status and location method.

### CRS and measurement

A CRS defines how coordinates relate to the Earth. EPSG:4326 is commonly used for longitude and latitude. It uses degrees, so planar distance calculations in that CRS are generally inappropriate.

Use a suitable local projected CRS for distance and area calculations. Choose a CRS appropriate to the study area and measurement needs, such as a local State Plane or UTM CRS. For large, multi-zone, or continental studies, select a method designed for that extent rather than assuming one local projection is suitable everywhere.

Changing a CRS with `to_crs()` transforms coordinates. Assigning a CRS with `set_crs()` labels existing coordinates without transforming them. Do not use `set_crs()` to repair coordinates unless their actual CRS is known.

## Recommended Workflow

### 1. Define the intended output

Before processing, establish:

- What one row should represent.
- The geographic extent and required precision.
- Which facility types and statuses to include.
- Whether the analysis needs facility points, parcels, campuses, or administrative-area summaries.
- The required date or time period.
- Required output format and fields.
- Whether external geocoding or data services are permitted.

These decisions affect source selection, deduplication, geocoding thresholds, and output interpretation.

### 2. Inventory and preserve inputs

Record file names, source organizations, download or access dates, source publication dates, licenses, and any provided documentation. Keep raw files unchanged.

Common Python packages include:

- `pandas` for tabular data.
- `geopandas` for vector spatial data.
- `shapely` for geometry operations.
- `pyproj` for CRS handling.
- `requests` for permitted web services.
- `pyarrow` for GeoParquet support.
- `rapidfuzz` for optional fuzzy text comparison.

Check available package versions and formats before relying on a particular method. GeoPandas spatial indexing, geometry repair, file-format support, and method behavior can vary by version.

### 3. Inspect schema, values, and geometry

For each source, inspect:

- Row count and column names.
- Data types and null counts.
- Unique values for status, type, state, and source fields.
- Duplicate source identifiers.
- Address completeness.
- Coordinate ranges and declared CRS.
- Geometry types, empties, and invalid geometries.

Do not infer a CRS solely because coordinates appear plausible. Confirm it from source metadata or documentation.

### 4. Standardize fields without losing provenance

Create a consistent schema, but retain raw fields where practical. Typical fields include:

| Field | Meaning |
|---|---|
| `facility_id` | Internal stable identifier for the prepared record |
| `source_id` | Identifier from the source |
| `source_name` | Source organization or dataset |
| `source_date` | Date associated with the source |
| `facility_name` | Chosen display name |
| `facility_type` | Harmonized broad type |
| `status` | Normalized status, with unknown distinguished from inactive |
| `address_raw` | Original address |
| `address_std` | Standardized address, if available |
| `geocode_method` | Method or provider used to locate the record |
| `geocode_quality` | Source-provided score or documented quality class |
| `review_status` | For example, `not_reviewed`, `accepted`, or `needs_review` |
| `geometry` | Location geometry |
| `crs` | Stored in the dataset metadata; document in accompanying notes |

Avoid replacing a null with a guessed value. Distinguish `unknown`, `not reported`, and `not applicable` where the source semantics support those distinctions.

### 5. Normalize addresses carefully

Standardization can improve matching but can also erase meaningful distinctions. Preserve the original address and apply changes to a separate field.

Typical operations include trimming whitespace, normalizing capitalization, standardizing state or country codes, and parsing postal codes. Use a vetted address parser or authoritative postal reference when needed. Do not assume that simple string cleanup fully validates an address.

### 6. Geocode when necessary

Geocode only when coordinates are absent, unusable, or inadequate for the intended task.

Before geocoding:

- Confirm that the address fields are appropriate for location lookup.
- Check the provider’s terms, rate limits, attribution requirements, and retention rules.
- Do not send protected health information, patient records, or other sensitive attributes.
- Retain the geocoder’s response fields needed to assess the match.
- Cache results where permitted and record the geocoding date.

Classify results for review. For example:

- **High confidence:** precise match to the expected street address or facility.
- **Review:** partial, ambiguous, interpolated, postal-code, or locality-level match.
- **Unmatched:** no suitable result.
- **Manually verified:** checked against an authoritative source or imagery, with reviewer and date recorded if appropriate.

The categories and thresholds must be based on the provider’s documented scoring system and the project’s accuracy needs. A score from one provider is not directly comparable to another provider’s score.

Do not silently substitute a city or postal-code centroid for a facility location. If an approximate fallback is necessary, flag it explicitly and avoid treating it as a precise point.

### 7. Validate and transform coordinates

For point layers, check that:

- The geometry is non-empty and has the expected type.
- Longitude and latitude are in plausible ranges when using geographic coordinates.
- Coordinates are not swapped.
- The feature falls within the expected region, allowing for legitimate border or offshore cases.
- A declared CRS agrees with the coordinate values and source documentation.

A coordinate range check can catch errors but cannot prove a location is correct. Spatial checks should be combined with source documentation and visual review for uncertain cases.

### 8. Identify duplicates without over-merging

There are several kinds of duplicates:

- Exact duplicate rows.
- Repeated source records.
- Same site represented by multiple feeds.
- Multiple legitimate facilities at the same address.
- Different records for different services within one campus.
- Repeated organization records with different site locations.

Use a staged approach:

1. Remove only exact duplicate rows when appropriate.
2. Match reliable source identifiers.
3. Compare normalized names and addresses.
4. Compare spatial proximity in a suitable projected CRS.
5. Review borderline matches against source evidence.

Do not merge solely because two points are close or addresses match. Co-located services and multiple tenants can be legitimate. Preserve a crosswalk of merged source IDs and the reason for each merge. If uncertainty remains, flag candidate duplicates rather than deleting records.

### 9. Enrich with spatial boundaries

Administrative boundaries, census geographies, and service areas can be attached with a spatial join. Confirm boundary vintage, CRS, geometry quality, and intended assignment rule.

Common choices include:

- Point-in-polygon assignment for a facility point.
- Nearest-feature assignment when no polygon contains the point, with a distance limit and a flag.
- Area-weighted allocation for population or other area-based values, when justified.

Boundary points can match multiple polygons under some predicates. Decide how to handle points on borders, record the rule, and inspect multiple matches. A spatial join can increase row count; check that enrichment did not unintentionally duplicate facility records.

### 10. Export and document

Choose a format suited to the downstream use:

- **GeoPackage:** portable, supports multiple layers, and preserves CRS and geometry.
- **GeoParquet:** efficient for larger analytical workflows; verify tool compatibility.
- **Shapefile:** use only when required; it has field-name, type, encoding, and geometry limitations.
- **CSV:** suitable for tabular exchange if coordinates and CRS are explicitly represented; CSV does not natively store a geometry object.

Include a concise data dictionary and processing notes: sources, dates, CRS, filtering, geocoding, deduplication, spatial joins, unresolved issues, and known limitations.

## Implementation Pattern

This example demonstrates basic inspection, standardization, coordinate validation, CRS transformation, and GeoPackage export. Adapt field names and rules to the source. It assumes the input has documented longitude and latitude fields in EPSG:4326.

```python
from pathlib import Path

import geopandas as gpd
import pandas as pd

INPUT = Path("facilities.csv")
OUTPUT = Path("prepared_facilities.gpkg")

df = pd.read_csv(INPUT, dtype={"postal_code": "string"})

required = {"facility_name", "longitude", "latitude"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing required fields: {sorted(missing)}")

# Preserve original values before standardization.
df["facility_name_raw"] = df["facility_name"]
df["facility_name"] = (
    df["facility_name"]
    .astype("string")
    .str.strip()
    .replace("", pd.NA)
)

# Parse coordinates explicitly. Invalid values become null and are reported.
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")

bad_coordinates = (
    df["longitude"].isna()
    | df["latitude"].isna()
    | ~df["longitude"].between(-180, 180)
    | ~df["latitude"].between(-90, 90)
)

print(f"Rows with missing or out-of-range coordinates: {bad_coordinates.sum()}")

# Exclude invalid coordinates from the point layer, but retain them separately
# if they need to be repaired or reviewed.
valid = df.loc[~bad_coordinates].copy()

gdf = gpd.GeoDataFrame(
    valid,
    geometry=gpd.points_from_xy(valid["longitude"], valid["latitude"]),
    crs="EPSG:4326",
)

# Transform only when the intended local/projected CRS is known.
# Replace with a CRS appropriate to the study area and measurement task.
projected_crs = "EPSG:XXXX"  # Select and document an appropriate CRS.
if "XXXX" not in projected_crs:
    gdf_projected = gdf.to_crs(projected_crs)
else:
    gdf_projected = None

# Store the geographic point layer, unless a different output CRS is required.
gdf.to_file(OUTPUT, layer="facilities", driver="GPKG")

print(f"Exported {len(gdf)} valid point records to {OUTPUT}")
```

The placeholder CRS must be replaced before using the projected layer for distance or area calculations. Do not export a placeholder CRS.

### Example: spatially join facilities to polygons

```python
import geopandas as gpd

facilities = gpd.read_file("prepared_facilities.gpkg", layer="facilities")
areas = gpd.read_file("administrative_areas.gpkg", layer="areas")

if facilities.crs is None or areas.crs is None:
    raise ValueError("Both layers must have a known CRS.")

areas = areas.to_crs(facilities.crs)

# Choose the predicate based on the boundary-assignment policy.
joined = gpd.sjoin(
    facilities,
    areas[["area_id", "geometry"]],
    how="left",
    predicate="within",
)

# A facility may have multiple matches at a boundary or because of overlapping
# polygons. Investigate before selecting or aggregating a single assignment.
match_counts = joined.groupby("facility_id").size()
multiple_matches = match_counts[match_counts > 1]
print(f"Facilities with multiple spatial matches: {len(multiple_matches)}")
```

If the facility point may lie exactly on a polygon boundary, `within` can leave it unmatched. A different predicate or an explicit border-resolution rule may be appropriate. Do not change predicates merely to eliminate unmatched records without examining the consequences.

### Example: check geometry basics

```python
gdf = gpd.read_file("prepared_facilities.gpkg", layer="facilities")

print("CRS:", gdf.crs)
print("Rows:", len(gdf))
print("Geometry types:", gdf.geom_type.value_counts(dropna=False).to_dict())
print("Empty geometries:", int(gdf.geometry.is_empty.sum()))
print("Missing geometries:", int(gdf.geometry.isna().sum()))

if gdf.crs is None:
    raise ValueError("Output geometry has no CRS.")

unexpected = ~gdf.geom_type.eq("Point")
if unexpected.any():
    print(f"Unexpected non-point geometries: {int(unexpected.sum())}")
```

For non-point input geometries, do not automatically use centroids as facility locations. Choose a representative point only if appropriate to the source geometry and intended use, and document the method.

## Common Errors and How to Prevent Them

### Mislabeling a CRS

**Problem:** Coordinates are assigned a CRS that was not used by the source.

**Prevention:** Verify source metadata and coordinate conventions. Use `set_crs()` only to identify the CRS of unchanged coordinates; use `to_crs()` to transform coordinates.

### Swapped latitude and longitude

**Problem:** Coordinates are created with reversed fields, often placing points far from the intended area.

**Prevention:** Confirm the input field order and inspect coordinate ranges and maps. `points_from_xy` expects x then y—typically longitude then latitude for geographic coordinates.

### Measuring in degrees

**Problem:** Distances or buffers are calculated directly in EPSG:4326 and interpreted as meters.

**Prevention:** Transform to a suitable projected CRS before planar distance or buffer operations. Document the projection and units.

### Treating geocoder output as exact

**Problem:** Postal-code, street-segment, or locality matches are treated as a verified facility entrance.

**Prevention:** Retain match type and confidence, define review thresholds, and distinguish approximate from verified locations.

### Over-deduplicating

**Problem:** Separate clinics, tenants, or services at a shared address are merged.

**Prevention:** Combine identifiers, names, addresses, coordinates, and source context. Preserve a duplicate-candidate table and audit decisions.

### Under-deduplicating

**Problem:** The same site appears multiple times due to spelling variations, abbreviations, or multiple sources.

**Prevention:** Normalize comparison fields, use identifiers where possible, and conduct proximity-assisted review. Do not rely on exact name matching alone.

### Losing source provenance

**Problem:** Standardized values replace raw values, making decisions impossible to audit.

**Prevention:** Retain source fields, source identifiers, source dates, and transformation notes.

### Unexpected row multiplication after a join

**Problem:** Overlapping polygons or multiple spatial matches create repeated facility rows.

**Prevention:** Compare row counts and match counts before and after joins. Define a border and overlap rule.

### Invalid or misleading fallback locations

**Problem:** Missing coordinates are filled with a city, postal-code, or administrative centroid without a warning.

**Prevention:** Keep unmatched locations null or add a clearly labeled approximate location and quality flag. Never imply that a fallback centroid is the facility itself.

### Export loss or truncation

**Problem:** Shapefile field limits, unsupported types, or encoding issues alter the output.

**Prevention:** Prefer GeoPackage or GeoParquet where supported. Reopen the exported file and compare its schema, row count, CRS, and geometry.

## Quality Assurance and Verification

A prepared dataset is not complete until its results have been checked. At minimum, verify the following.

### Input and transformation checks

- Raw inputs remain unchanged and can be identified.
- Source, access, and processing dates are recorded.
- Field mappings and normalization rules are documented.
- Row counts are reported at each major stage.
- Excluded records have a recorded reason or are recoverable from the retained raw data.
- Nulls and unknown values have not been silently converted to valid-looking values.

### Location checks

- CRS is present and matches the documented coordinate system.
- Coordinates are in plausible ranges for the declared CRS.
- Longitude and latitude have not been swapped.
- Invalid, empty, and missing geometries are counted and handled explicitly.
- Facility locations fall within the expected extent, with exceptions reviewed.
- A sample of locations is compared with trusted source information or visualized.
- Approximate, unmatched, and manually verified locations are distinguishable.

### Record and join checks

- Stable identifiers are unique where they are expected to be unique.
- Duplicate candidates and merge decisions are documented.
- Spatial joins do not unexpectedly increase row counts.
- Multiple matches and unmatched facilities are counted.
- Boundary vintage and join predicate are recorded.

### Export checks

Reopen the exported data with the intended reader and check:

- Row count and layer name.
- CRS and geometry type.
- Required fields and data types.
- Null counts for key fields.
- Several known records and coordinates.
- Whether the output can be read by the expected downstream software.

For example:

```python
check = gpd.read_file("prepared_facilities.gpkg", layer="facilities")

assert check.crs is not None
assert len(check) > 0
assert check.geometry.notna().all()
assert check.geometry.geom_type.eq("Point").all()
```

These assertions are suitable only when every output record is expected to have a point geometry. If the workflow intentionally retains unresolved records separately, verify each output according to its role instead.

## Expected Outcomes

A successful preparation produces:

1. A documented, analysis-ready facility layer with a known CRS.
2. A consistent schema that retains important source identifiers and provenance.
3. Explicit status, type, and location-quality fields where supported by the inputs.
4. A report of missing, invalid, unmatched, approximate, duplicate-candidate, and multiply joined records.
5. Reproducible processing steps and a concise data dictionary.
6. Clear limitations, especially around facility status, service availability, location precision, and source coverage.

The workflow does not by itself prove that a facility is currently open, licensed, accepting patients, or providing a particular service. Those properties must be confirmed from suitable sources with appropriate dates.

## Minimum Deliverable Checklist

Before handing off a prepared dataset, confirm:

- [ ] Source files and source dates are documented.
- [ ] The meaning of a row is defined.
- [ ] Original names, addresses, and identifiers are retained where feasible.
- [ ] Facility categories and status mappings are documented.
- [ ] CRS is known, correctly assigned, and included in the output.
- [ ] Geocoding quality and unresolved matches are visible.
- [ ] Deduplication rules are documented and conservative.
- [ ] Spatial-join behavior and boundary handling are checked.
- [ ] Output has been reopened and validated.
- [ ] Known limitations and intended-use caveats accompany the data.