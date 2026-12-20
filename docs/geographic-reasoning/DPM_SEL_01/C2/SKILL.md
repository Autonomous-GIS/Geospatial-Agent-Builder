# Python tabular-to-spatial conversion

## Purpose and scope

Use this skill when turning records in CSV, spreadsheets, database query results, or pandas-like tables into **vector features** with attributes and geometries. It focuses on coordinate columns and encoded WKT/WKB, with advice for output and quality assurance. It does not prescribe geocoding every address, rasterization, or one geometry type for all tables. Address-only records need a separately authorized geocoding workflow; an address string is not itself a coordinate.

Assume Python with pandas and GeoPandas, plus Shapely/pyproj as dependencies. Check installed versions and API behavior when code must run in a constrained environment. The input schema, coordinate system, intended feature model, and destination driver are not assumed. Preserve an immutable source table or copy, stable row identifiers, and conversion provenance.

## GIScience-first choice: what geographic object does each row actually describe?

**Construct geography from the observation model, not from a convenient pair of numeric columns.** The first decision is whether a table represents places, events, measurements, paths, areas, or aggregated reports. Converting rows to geometries without this distinction can produce technically valid but scientifically false locations.

Before selecting a geometry, follow this reasoning process:

1. **Identify the phenomenon and unit.** Ask what one record represents: a physical site, a person/event at a site, a measurement associated with a sensor, a region-wide summary, a route vertex, a facility, or an administrative unit. Distinguish the feature of interest from where the observation was recorded or reported.
2. **Identify location evidence and its support.** Determine whether available x/y values denote an observed site, sampled point, address, centroid, bounding-box corner, projected easting/northing, or generalized/privacy-preserving position. An area-level statistic is not point-specific simply because a centroid can be computed.
3. **Compare representation options.** Use point geometry for genuine point locations; preserve authoritative area/route geometry when observations refer to polygons or networks; treat coordinate sequences as lines only when grouping and order are established. Do not spatialize ambiguous data merely to satisfy an output-format requirement.
4. **Recover geodetic context.** Determine source datum, CRS, axis order, units, positional precision, and area of use from provenance. Assign known metadata; transform only after the source definition is verified. Explain how these choices affect what locations mean on the Earth's surface.
5. **Assess geographic fitness for use.** Check whether values fall in plausible physical regions, whether duplicate coordinates are meaningful, whether locations violate expected boundaries or distribution, and whether systematic gaps reflect the collection process. Inspect positional uncertainty, not only geometry validity.
6. **Choose the least assumptive product.** Preserve raw location fields and stable record IDs; create derived geometry only when supported. If the location is unresolved, retain a nonspatial row with an explicit status instead of inventing an accurate-looking point.

**Decision record:** observed entity, source location evidence, geographic support and accuracy, geometry choice and rejected alternatives, CRS evidence, rows not safely spatialized, and geographic meaning of the result. This is a reusable requirement regardless of the data format or place.

## Choose a geometry source and feature model

First inspect columns, data types, representative values, null rates, metadata, and units. Ask what one row represents and what geometry the task requires. A pair of numbers may be a point, a vertex in a route, or something else; it does not justify grouping rows into lines or polygons. Keep one-row/one-feature correspondence unless grouping rules are explicit. Do not deduplicate coincident coordinates automatically: distinct events can occur at the same place.

Prefer, in order of available evidence rather than a fixed field-name heuristic:

- **Coordinate fields** when the table gives a coordinate pair and the task means a point per row. Use `geopandas.points_from_xy(x, y)` or `GeoSeries.from_xy`; in geographic coordinates x is longitude and y is latitude. Explicitly name columns in code, never rely on table order. For projected coordinates, x/y may be easting/northing or another axis convention; confirm metadata.
- **WKT/WKB geometry fields** when they already encode intended line, polygon, multipart, Z, or other geometries. Parse with Shapely (`shapely.from_wkt` / `shapely.from_wkb`, or compatible GeoPandas constructors). WKT/WKB geometry encoding does not by itself reliably communicate the table's CRS; obtain CRS separately. A WKB value may be bytes, hex, or database-specific encoding; decode according to the actual source representation rather than blindly treating all strings as bytes.
- **Other encodings** (coordinate arrays, nested JSON, separated vertices) only after establishing their schema, coordinate order, grouping key, and geometry semantics. Treat a competing geometry field and coordinate columns as a consistency check, not permission to silently choose one.

Retain source coordinate fields when useful for auditability. Use a GeoDataFrame with an explicit active geometry column, and retain a stable source ID; don't mistake the pandas index for a durable identifier.

## CRS: identify first, assign versus transform

A CRS describes how coordinate values relate to the Earth; it is not decoration. Determine the **source CRS**, coordinate units, axis convention, datum, and any vertical/Z meaning from authoritative metadata (producer documentation, data dictionary, database metadata, sidecar file, or an explicit user statement). Numeric ranges and a plausible-looking map are sanity checks, not proof of CRS. If unknown, preserve values and state the uncertainty; do not invent an EPSG code.

- **Assign** a known CRS to unchanged coordinates: `gdf = gdf.set_crs(source_crs)`. This sets metadata; it does not move coordinates. Use `allow_override=True` only when correcting known-wrong metadata and document why.
- **Transform** known coordinates into another CRS: `gdf = gdf.to_crs(target_crs)`. The active geometry must have a correct source CRS first. Do not use `set_crs(target)` as a substitute for projection.
- For geographic data, pass x=longitude, y=latitude to GeoPandas' XY constructor. Check whether input column labels and source documentation agree; strings such as `lat`/`lon` can be swapped or mislabeled. EPSG axis metadata and geometry coordinate order are distinct issues: follow the API's documented x/y convention and inspect a known location.
- Select a target CRS based on downstream purpose and area of use. Longitude/latitude is convenient for interchange and display; distance/area operations usually need an appropriate projected CRS and units. Avoid claiming metric distances/areas from degrees.
- For long or global geometries, dateline crossings, high-accuracy transformations, or vertical coordinates, basic vertex reprojection may be insufficient. Check transformation grids, area of use, and geodetic requirements; use an appropriate geodesic or specialized workflow when needed.

### Geographic error diagnosis before coding around invalid rows

When a record appears outside the region, investigate the geographic reason rather than dropping it immediately: swapped longitude/latitude, mislabeled easting/northing, wrong datum or units, a source actually covering more than one region, historical/admin boundary mismatch, or a true outlier. Record which explanation the metadata or a known control location supports. Do not filter solely by a preconceived bounding box if the geographic coverage is not independently established.

When many rows collapse to one coordinate, check whether it is a real shared facility, a reporting-office address, an intentionally generalized location, or a digitization error. Decide whether rows remain separate observations before deduplication. When a supposed point actually summarizes a census tract or watershed, preserve its source-area ID and area support even if a display point is created. Representation should never manufacture finer spatial precision than the underlying measurement.

## Row validity and diagnostics

Create an explicit row-level acceptance/rejection ledger before dropping anything. Preserve original row IDs and raw fields. For coordinate columns, parse numerics intentionally (e.g. `pandas.to_numeric(..., errors="coerce")`) and distinguish original missing, malformed/non-numeric, non-finite, and policy-invalid values. If and only if the coordinates are confirmed longitude/latitude, check longitude in [-180, 180] and latitude in [-90, 90]; those geographic bounds do not apply to projected coordinates. Also flag suspicious zeros, swapped axes, repeated coordinates, and out-of-area bounds for review rather than treating every such record as invalid.

For existing geometries, parse errors and topological invalidity are different. Record failures by source ID; do not silently convert parse failures to nulls. Check null geometries, empty geometries, `is_valid`, and geometry type separately. `isna()` does not identify empty geometries. Repair invalid features only when the task permits it: `make_valid` can change type or topology (e.g. polygon to line or collection), so inspect repaired type, emptiness, and meaningful spatial effect. Do not buffer(0) or otherwise repair blindly. Keep rejected or repaired records and reasons accessible.

Report at minimum: input rows; output features; parse/coordinate rejects; null and empty geometry counts; invalid count before/after any repair; geometry-type distribution; duplicate IDs; and any dropped, grouped, exploded, or deduplicated rows. Make deliberate policy choices about whether incomplete rows remain as null geometry or are excluded; never silently lose them.

## Practical implementation pattern

This pattern is for confirmed point records in a known source CRS; substitute real field names and CRS only from metadata. It keeps source coordinates and a source-row identifier, and separates invalid rows for review rather than pretending they disappeared.

```python
import numpy as np
import pandas as pd
import geopandas as gpd

# df is the unchanged input table; replace these names with confirmed schema fields.
work = df.copy()
if "source_id" not in work:
    work["source_id"] = work.index  # Prefer an actual stable key when available.

x = pd.to_numeric(work["longitude"], errors="coerce")
y = pd.to_numeric(work["latitude"], errors="coerce")
# Geographic bounds are valid only because these fields/CRS are confirmed lon/lat.
ok = (x.notna() & y.notna() & np.isfinite(x) & np.isfinite(y)
      & x.between(-180, 180) & y.between(-90, 90))
accepted = work.loc[ok].copy()
rejected = work.loc[~ok].copy()  # Keep IDs and raw values; add reason codes in production.

geometry = gpd.points_from_xy(x.loc[ok], y.loc[ok], crs="EPSG:4326")
points = gpd.GeoDataFrame(accepted, geometry=geometry, crs="EPSG:4326")
# Optional: only after source CRS is known and target use is specified.
# points = points.to_crs(target_crs)
```

If using projected coordinates, do not reuse the longitude/latitude bounds check or label columns `longitude`/`latitude` without evidence. For WKT, parse with an error policy that records bad rows, e.g. parse per row with exception capture (or Shapely's vectorized `from_wkt` with a deliberate `on_invalid` choice); for WKB, confirm whether values are bytes or hex before parsing. After parsing, validate geometry contents and CRS independently.

### GIScience validity test: can the output be interpreted geographically?

Add a semantic review to schema, coordinate and file checks. For a small sample of representative, extreme and rejected records, trace the observed entity and location back to the source: Does the geometry locate the event, the recording station, or merely its reporting area? Does a transformed coordinate fall within the source's expected territory for an independently documented reason? Can a reader tell which features are point-specific and which only represent area-level information?

Compare geographic distributions by source class, time and uncertainty category when available. If many points appear along a single line or administrative centroid, inspect the source geocoding/assignment mechanism before declaring a real spatial pattern. Record the proportion and geography of records lacking defensible locations. A successful round trip through GeoPackage proves preservation of a representation, not that the representation was scientifically justified.

**Recovery rule:** correct the documented field/CRS/feature interpretation, regenerate geometry, repeat geographic spot checks and file read-back, then explain any remaining mismatch. Do not repair a suspicious map through silent snapping, coordinate swaps, arbitrary CRS assignments or mass deletion.

## Output choices and verification

Choose a destination format based on consumer requirements and schema. GeoPackage is often a practical single-file vector option; GeoJSON is useful for interchange with coordinate conventions expected by its specification; Shapefile has legacy field-name/type and multi-file constraints. Confirm actual driver support and write-engine version. Preserve meaningful IDs and field types; explicitly decide whether to write an index. Avoid truncating/renaming attributes without documenting a mapping.

Write using `GeoDataFrame.to_file(...)` or another suitable driver interface. Re-open the written dataset (`gpd.read_file`) and verify against the intended result, not just a successful write call:

1. **Rows and attributes:** compare expected versus reopened feature counts; inspect required IDs, field names/types, null behavior, and a few values. Explain differences due to intentional filtering/grouping.
2. **Geometry:** confirm active geometry exists; expected type(s), null/empty/invalid counts, and bounds; compare representative source coordinates or parsed geometries with reopened values (allowing only format-appropriate precision changes).
3. **CRS:** compare the reopened CRS to the intended output CRS, and inspect a known location or transform a small set back to source CRS. CRS metadata appearing in the file is not evidence that source coordinates were correctly identified.
4. **Spatial plausibility:** inspect total bounds and plot against a trustworthy reference layer in a matching CRS. Check for axis swaps, unit mistakes, outliers, antimeridian artifacts, and features outside expected area. A plot is a diagnostic, not proof.
5. **Reproducibility:** save source path/version, input row count, field mapping, source/target CRS, rejected IDs/reasons, software versions, transformation/repair choices, output path/driver, and verification results.

## Common failures and expected outcomes

- **Wrong x/y order:** points land in the wrong region or bounds look implausible. Fix field mapping based on metadata/known locations; do not merely relabel CRS.
- **Unknown CRS treated as EPSG:4326:** output may serialize cleanly but be geographically wrong. Preserve uncertainty and request CRS evidence.
- **`set_crs` used to project:** coordinates remain unchanged. Use `to_crs` after correct source CRS assignment and verify coordinate movement/bounds.
- **Degree values used as metres:** distances/areas are invalid for the claimed units. Reproject to a suitable projected CRS or use geodesic calculations.
- **Bad rows silently coerced or dropped:** counts and provenance no longer reconcile. Retain raw records and report row-level reasons/counts.
- **Parsing accepted as geometry validity:** successfully parsed polygon may still be topologically invalid; explicitly check validity and geometry type.
- **CRS omitted from WKT/WKB assumption:** coordinates exist but location cannot be interpreted. Acquire CRS metadata separately.
- **Output file exists but was altered:** driver changes attributes, geometry types, nulls, or CRS handling. Reopen output and inspect schema and samples.

Expected successful outcome: a documented GeoDataFrame or saved vector dataset whose geometry construction matches the stated row semantics, whose CRS provenance is explicit, whose exceptions are accounted for, and whose read-back checks pass. If CRS or geometry intent cannot be established, provide the untransformed data plus clear limits and diagnostics rather than presenting an unsupported spatial result as correct.

## Geographic representation acceptance criteria

Before accepting the geometry, verify that it locates the *actual feature or observation support*—not merely a convenient coordinate such as a reporting-office address or polygon centroid. For each supported geometry type, establish what the record represents, the source of its position, coordinate accuracy, spatial coverage and correct CRS. Use reference locations and feature-level examples to investigate improbable positions, repeated coordinates and missing regions. Keep the original record and location evidence available for audit. Coordinate transformation and file round-tripping establish technical consistency, but they cannot validate an incorrect geographic interpretation. When meaning or position cannot be established, retain the uncertainty explicitly and avoid claiming point-level precision.

## Evidence and validation status

This guidance was checked against current GeoPandas and Shapely API documentation for point construction, CRS assignment/transformation, WKB parsing, missing versus empty geometries, and vector writing. API details can vary by installed version. No independent case suite or side-by-side evaluation was available in this build; the code example is a documented pattern, not a claim of automated validation on arbitrary input schemas. Before execution, test with the actual environment, schema, and a small known-location sample.

## Decision rules and supporting evidence

### choose-source-and-point-order

When: When a table may encode location in coordinate columns, WKT/WKB, or multiple competing representations.

Action: Inspect schema and sample values; choose the representation that matches stated feature semantics. For confirmed geographic coordinates construct points with x=longitude and y=latitude; retain source IDs/values and compare competing encodings rather than silently choosing one.

Limits: XY does not determine whether rows should become points, paths, or polygons. Coordinate columns alone do not prove CRS or source axis convention. WKT/WKB parsing does not establish CRS and syntactic parsing is not full geometry validity.

Check: Compare field mapping, record-to-geometry count, several output coordinates against input values, geometry-type distribution, and any alternate geometry representation; flag discrepancies.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.points_from_xy.html), [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.from_wkb.html)

### crs-assign-v-transform

When: When constructing geometries from coordinates with CRS metadata missing or when preparing output in another coordinate system.

Action: Establish source CRS and axis/units from metadata. Use set_crs only to label unchanged coordinates with a known CRS; use to_crs to transform coordinates after source CRS is correct. Check known locations and target purpose.

Limits: Never infer CRS solely from coordinate ranges or assign a guessed CRS to make output accepted. Reprojection does not repair wrong source coordinates; special care is required for dateline-spanning, geodesic, vertical, or high-accuracy operations.

Check: Confirm source CRS evidence; check that assignment leaves coordinates unchanged and transformation changes coordinates as expected; inspect output CRS, bounds, and a known location.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.set_crs.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoDataFrame.to_crs.html)

### account-for-bad-and-empty-rows

When: When parsing coordinates or geometries and encountering missing, malformed, non-finite, out-of-policy, empty, or invalid values.

Action: Maintain source IDs and raw values; classify parse failures, nulls, empties, invalid geometries, and policy rejects distinctly. Record counts and reasons, and only drop rows under an explicit task policy. Treat repair as a reviewed transformation that may alter geometry type.

Limits: Longitude/latitude range checks apply only when geographic lon/lat is confirmed; projected values may exceed those limits. A parse success does not prove topological validity. Do not silently coerce/reject or repair.

Check: Reconcile input = retained + rejected (and any intentional aggregation/explode accounting); inspect row IDs and reasons; separately count null, empty, invalid and repaired geometries before and after action.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.from_wkb.html), [Missing and empty geometries — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/missing_empty.html)

### match-geometry-to-row-semantics

When: When the table's row granularity and expected spatial feature type are uncertain or when converting one row into more/less than one geometry.

Action: Resolve intended feature meaning and grouping rules before constructing geometries. Preserve one row per feature unless an explicit rule says to group, explode, or deduplicate; retain a stable key and verify output geometry types/counts.

Limits: A coordinate pair alone does not determine geometry type or feature identity. Coincident points need not represent duplicates; aggregation and grouping require explicit semantics.

Check: Compare the stated row-to-feature contract with feature counts and geometry-type distribution; verify group keys and sample geometries where grouping or transformation occurs.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.points_from_xy.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.GeoDataFrame.to_crs.html)

### write-and-readback-verify

When: After converting a table and writing a vector dataset, or when selecting among output formats/drivers.

Action: Choose a driver based on downstream compatibility and schema constraints; write explicit fields/ID/index choices, then reopen the output and verify count, attributes, CRS, bounds, geometry types, null/empty/valid status, and representative geometries.

Limits: Driver/engine behavior varies by software version and can alter schema or representation. Successful serialization does not validate CRS provenance or geographic correctness; use target-format documentation and avoid assuming all drivers preserve all field types.

Check: Reopen with GeoPandas/OGR, compare counts and critical attributes to the intended in-memory result, inspect CRS and bounds, and compare samples for geometry equality or justified precision differences.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.to_file.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.to_file.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional guidance; no independent supplied evaluation suite was available, and the declared tool set in this build did not expose run_checks.
- The example was only smoke-tested in the build environment (GeoPandas 1.2.0, pandas 2.3.3, NumPy 2.4.6) on a small synthetic lon/lat table; this is not comprehensive validation across drivers, schemas, coordinate systems, or library versions.
- CRS and geometry semantics remain dataset-specific and cannot be inferred from the skill alone; future agents must obtain metadata and verify known locations.
- No guarantee of semantic correctness or improvement on unseen GIS tasks; examine published evidence and adapt to installed library versions.
