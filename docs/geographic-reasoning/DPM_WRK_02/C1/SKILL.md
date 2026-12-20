# Python GIS Road Inventory Preparation

## Purpose

Prepare road-centerline and road-network data for reliable analysis, mapping, asset management, routing, or integration with other datasets using Python. This skill covers inspection, normalization, geometry repair, attribution, segmentation, measurement, validation, and delivery.

The goal is **not** to make every dataset conform to one universal schema. Preserve source information, document transformations, and apply only changes justified by the intended use.

## When to use this skill

Use this skill when asked to:

- Inspect or clean road centerlines.
- Standardize road attributes or classifications.
- Calculate road lengths, segment counts, or inventory totals.
- Split roads at intersections or specified boundaries.
- Integrate roads with administrative boundaries, address points, parcels, or other assets.
- Prepare a road layer for network analysis, reporting, or delivery.
- Diagnose geometry, CRS, attribution, or topology issues in a road dataset.

## Operating principles

1. **Inspect before modifying.** Identify the source CRS, geometry type, schema, nulls, duplicates, and apparent data quality issues first.
2. **Preserve source values.** Keep original identifiers and attributes. Write cleaned or standardized values into new fields unless replacement is explicitly requested.
3. **Do not infer more than the data supports.** A line crossing is not necessarily a road intersection; roads may pass over or under one another.
4. **Keep transformations reproducible.** Record input files, software versions, CRS choices, parameters, and output checks.
5. **Measure in an appropriate CRS.** Never assume coordinates are meters or that the layer’s current CRS is suitable for length calculations.
6. **Treat geometry edits as consequential.** Snapping, dissolving, splitting, and deduplication can change meaning. Apply them only for a defined purpose and validate the result.
7. **Report limitations.** State unresolved issues, assumptions, and any features excluded from the final inventory.

## Core concepts

### Road representation

A road inventory commonly consists of line features representing:

- Road centerlines, divided carriageways, or individual lanes.
- Whole named roads or shorter network segments.
- Public roads, private roads, trails, ramps, or other transport classes.
- Physical roads, legal routes, or administrative records.

These representations are not interchangeable. For example, a divided highway may be represented by two lines, while a local road may be represented by one. Do not assume that feature count equals road count, or that a road name uniquely identifies a physical road.

### Coordinate reference systems

A layer’s CRS defines how its coordinate values relate to the Earth.

- Use a suitable local projected CRS for planar operations such as buffers, snapping distances, and length calculations.
- Prefer an authoritative local CRS or an appropriate regional projection. Avoid selecting a projection solely because its units are meters.
- Use geodesic measurement when a suitable projected CRS is unavailable or when the measurement specification requires it.
- Reproject with `to_crs`; do not change CRS metadata with `set_crs` unless assigning a known, previously missing CRS.
- Confirm CRS and units before any distance-based operation.

### Geometry and topology

Road centerlines are usually `LineString` or `MultiLineString` geometries. Common problems include empty or null geometries, invalid geometries, duplicate records, multipart features, self-intersections, gaps, dangling ends, and lines that cross without a connecting junction.

Geometry validity and network connectivity are different questions:

- A geometry can be valid but disconnected from the road network.
- Two lines can intersect geometrically but represent a bridge and a road beneath it.
- A road network suitable for mapping may still be unsuitable for turn-by-turn routing without grade separation, access, direction, and turn information.

### Inventory measures

A length total depends on the definition of an inventory unit. Establish whether the requested measure refers to:

- Feature length.
- Unique physical road length.
- Route length.
- Lane-miles.
- Centerline miles.
- Length by jurisdiction, road class, or ownership.

Do not multiply or divide lengths for divided roads, lanes, or carriageways unless the specification explicitly calls for it.

## Recommended workflow

### 1. Confirm the task and deliverable

Before processing, determine:

- Intended use: mapping, reporting, asset management, or network analysis.
- Required feature granularity and segmentation rules.
- Required fields, classification scheme, units, and output format.
- Whether duplicate carriageways, private roads, ramps, trails, or inactive roads should be included.
- Whether lengths are planar or geodesic, and which units are expected.
- Whether the source is authoritative and whether edits may be made to it.

If requirements are unclear, state reasonable assumptions and keep them configurable rather than silently embedding them in code.

### 2. Inspect the source

Check:

- File, layer, and geometry type.
- CRS, axis units, and whether the CRS is known.
- Feature count and extent.
- Field names, types, nulls, and representative values.
- Null, empty, invalid, and multipart geometries.
- Duplicate IDs and likely duplicate geometries.
- Length distribution and unusually short or long features.

Use an inspection summary before writing output. Large datasets may require sampled inspection, but include total counts where practical.

### 3. Establish a working copy

- Preserve the original source.
- Create a working copy and retain a stable source identifier.
- Do not overwrite source fields when normalizing names or classifications.
- Keep a transformation log or metadata record.

A useful identifier scheme is to preserve the source ID and add a new processing ID if features are split. Split features should retain their source ID and receive a unique segment ID.

### 4. Normalize fields deliberately

Examples of safe normalization include:

- Trimming whitespace and normalizing text case in a new field.
- Mapping known aliases to a canonical road class.
- Parsing numeric values only after checking their formats.
- Standardizing null representations such as empty strings, `"NULL"`, or `"N/A"`.

Keep both the original and normalized fields when traceability matters. Document mappings and values that could not be classified.

### 5. Repair geometry only as needed

A conservative order is:

1. Identify null and empty geometries.
2. Identify invalid geometries.
3. Apply a repair operation only when it preserves the intended line representation.
4. Recheck geometry type, empties, validity, feature count, and length.
5. Record features dropped, repaired, or changed.

`make_valid` is primarily intended to address validity issues and can change geometry type. Confirm that outputs remain usable road lines. Do not silently discard geometries that become collections or non-line features.

Multipart-to-singlepart conversion is useful when downstream tools require one line per record, but it changes feature counts and requires new segment identifiers. It is not automatically necessary for every workflow.

### 6. Measure in the correct units

Project to an appropriate metric or other specified CRS before calculating planar length. Add a clearly named field such as `length_m` or `length_ft`, and document the measurement method.

If the requested output is in miles or kilometers, calculate from the documented base unit. Avoid storing an unlabeled field such as `length` when the units could be ambiguous.

### 7. Segment or overlay only for a defined reason

Segmentation may be required to:

- Split at network intersections.
- Create fixed-length segments.
- Split at jurisdiction boundaries.
- Create consistent reporting units.
- Support an asset or maintenance system’s required schema.

Before splitting, establish how attributes and identifiers transfer to new pieces. Preserve lineage to the original feature. For boundary overlays, decide how to treat lines lying on boundaries and whether partial segments are acceptable.

A spatial intersection between roads does not establish at-grade connectivity. Use bridge, tunnel, level, or similar attributes where available. If such information is absent, flag uncertain crossings rather than assuming they connect.

### 8. Attribute roads from other datasets

For spatial joins or overlays:

- Confirm both datasets use compatible CRSs.
- Choose the relationship intentionally: intersection, midpoint containment, maximum overlap, nearest feature, or another rule.
- Define tie-breaking behavior for features that match multiple records.
- Preserve join source IDs and relevant match distances or overlap measures.
- Treat nearest-neighbor assignment as an inference, not as ground truth.
- Check unmatched and multiply matched roads.

For administrative reporting, splitting roads at jurisdiction boundaries before assigning a jurisdiction may be more accurate than assigning an entire long feature based on its midpoint. The right method depends on the reporting specification.

### 9. Write a portable output

Prefer a format that preserves the intended schema and CRS, such as GeoPackage (`.gpkg`), unless the recipient requires another format.

- Use explicit layer names and field names.
- Avoid format-specific field-name or type truncation.
- Preserve stable identifiers and source lineage.
- Include a metadata note or processing report with CRS, length method, filtering rules, and date.
- Reopen the written output and validate it; a successful write call alone is not sufficient.

## Implementation guidance

The following examples use GeoPandas and Shapely. Exact behavior can vary with library versions and input formats; check the installed versions when reproducing a workflow.

### Inspect a layer

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg", layer="roads")

print("Features:", len(roads))
print("CRS:", roads.crs)
print("Geometry types:")
print(roads.geometry.geom_type.value_counts(dropna=False))
print("Fields:")
print(roads.dtypes)
print("Extent:", roads.total_bounds)

if roads.crs is None:
    raise ValueError("Source CRS is missing; establish it before spatial processing.")

print("Null geometries:", roads.geometry.isna().sum())
print("Empty geometries:", roads.geometry.is_empty.sum())
print("Invalid geometries:", (~roads.geometry.is_valid).sum())
```

Inspect representative attribute values with methods such as `value_counts(dropna=False)` and investigate unusual values rather than normalizing them blindly.

### Make a working copy and retain lineage

```python
work = roads.copy()

if "source_id" not in work.columns:
    # Use a real source identifier when available. This fallback is only
    # stable for this unchanged input ordering.
    work["source_id"] = work.index.astype(str)

work["processing_id"] = range(1, len(work) + 1)
```

If the source has no stable identifier, document that limitation. A row number is not stable if source ordering changes.

### Reproject and calculate length

```python
# Replace with an appropriate CRS for the study area and measurement purpose.
metric_crs = "EPSG:XXXX"

roads_metric = work.to_crs(metric_crs)

if roads_metric.crs is None:
    raise ValueError("Working CRS is missing.")

roads_metric["length_m"] = roads_metric.geometry.length
roads_metric["length_km"] = roads_metric["length_m"] / 1000
```

`EPSG:XXXX` is a placeholder, not a usable CRS. Select and verify the real CRS for the study area. Planar lengths in a projected CRS are not automatically ground-truth measurements; document the chosen method and its suitability.

For geodesic measurement, use a geodesic method appropriate to the geometry and ellipsoid, such as `pyproj.Geod`, and document how multipart lines and units are handled.

### Inspect and repair geometries conservatively

```python
# Keep a record of problematic input features before editing.
empty_mask = work.geometry.isna() | work.geometry.is_empty
invalid_mask = ~work.geometry.is_valid

print("Null or empty:", int(empty_mask.sum()))
print("Invalid:", int(invalid_mask.sum()))
```

For geometries that need repair, use a workflow that tests output types and retains a record of changes. Depending on the GeoPandas and Shapely versions, `shapely.make_valid` or the GeoSeries `make_valid` method may be available.

```python
import shapely

repair_mask = work.geometry.notna() & ~work.geometry.is_empty & ~work.geometry.is_valid

work.loc[repair_mask, "geometry"] = work.loc[
    repair_mask, "geometry"
].map(shapely.make_valid)

# Reinspect type, empties, and validity after repair.
print(work.geometry.geom_type.value_counts(dropna=False))
print("Empty after repair:", work.geometry.is_empty.sum())
print("Invalid after repair:", (~work.geometry.is_valid).sum())
```

If repair yields `GeometryCollection` or non-line geometries, decide explicitly whether to extract line components, retain the feature for review, or exclude it. Do not discard it without reporting the action.

### Check duplicates without deleting them automatically

Exact duplicate geometries can be detected, but may represent legitimate coincident records, opposite-direction carriageways, or repeated source records.

```python
# Exact WKB duplicates are a diagnostic, not proof of erroneous records.
nonempty = work[work.geometry.notna() & ~work.geometry.is_empty].copy()
duplicate_geometry = nonempty.geometry.to_wkb().duplicated(keep=False)

print("Features in exact-geometry duplicate groups:", int(duplicate_geometry.sum()))
```

Review duplicate groups using IDs, attributes, direction, and source lineage before removing any record. Near-duplicate detection requires a stated tolerance and a suitable projected CRS.

### Standardize a text field into a new field

```python
work["road_name_normalized"] = (
    work["road_name"]
    .astype("string")
    .str.strip()
    .replace({"": pd.NA})
)
```

This example requires `import pandas as pd`. More complex normalization should use an explicit mapping table, preserve the original value, and report unmapped categories.

### Spatial join with checks

```python
# Ensure the inputs use the same CRS before joining.
roads_for_join = work.to_crs(target_crs)
areas_for_join = areas.to_crs(target_crs)

joined = gpd.sjoin(
    roads_for_join,
    areas_for_join[["area_id", "geometry"]],
    how="left",
    predicate="intersects",
)

# A road can match multiple areas; inspect the resulting multiplicity.
matches_per_road = joined.groupby("processing_id").size()
print("Roads with multiple matches:", int((matches_per_road > 1).sum()))
print("Roads with no match:", int(joined["area_id"].isna().sum()))
```

Use a different predicate or a split-and-overlay workflow if the intended assignment rule requires it. A spatial join can duplicate road rows when there are multiple matches.

### Write and reopen output

```python
out_path = "roads_prepared.gpkg"
out_layer = "roads_prepared"

roads_metric.to_file(out_path, layer=out_layer, driver="GPKG")

check = gpd.read_file(out_path, layer=out_layer)

assert len(check) == len(roads_metric)
assert check.crs is not None
assert check.geometry.notna().all()
```

If null or empty geometries are intentionally retained, adapt the assertions and report the expected count. Also compare key fields, geometry types, and total lengths after writing and reopening.

## Method selection

| Need | Recommended approach | Important cautions |
|---|---|---|
| Calculate inventory length | Reproject to a suitable projected CRS, then measure | Confirm units, projection suitability, and whether the measure is centerline or another unit |
| Normalize classifications | Explicit mapping into a new field | Preserve originals and report unmapped values |
| Remove duplicate records | Review candidate duplicate groups using IDs and attributes | Coincident lines can be legitimate; do not deduplicate by geometry alone |
| Create singlepart records | Explode multipart lines and assign new IDs | Feature count changes; retain source lineage |
| Attribute a road to an area | Use the specified spatial relationship or split at boundaries | Long roads may span areas; intersects can produce multiple matches |
| Snap near-miss endpoints | Use only a documented tolerance in a suitable CRS | Can create false connections or alter road shape |
| Build a routable graph | Node appropriate at-grade intersections and retain direction/access and grade data | Geometric crossings alone do not establish connectivity |
| Repair invalid geometry | Apply a repair, then inspect type and shape changes | Repairs may produce non-line parts or materially alter geometry |

## Common errors and how to avoid them

### Treating missing CRS as EPSG:4326

A missing CRS does not mean longitude and latitude. Determine the source coordinate system from authoritative metadata or provider documentation. Assigning an incorrect CRS can make all later distances and joins wrong.

### Using degrees for length or distance

Geographic coordinates are angular units. Do not interpret `.length` on longitude/latitude geometries as meters or feet. Reproject appropriately or use a geodesic method.

### Changing CRS metadata instead of coordinates

`set_crs` assigns or overrides CRS metadata; it does not transform coordinates. Use `to_crs` to reproject coordinates.

### Deleting coincident roads automatically

Duplicate geometries may represent divided roads, overlapping routes, direction-specific records, or genuine source duplication. Review attributes and data specifications before deletion.

### Snapping every endpoint or intersection

Global snapping can connect bridges, tunnels, frontage roads, or nearby but separate roads. Choose a defensible tolerance, restrict snapping to appropriate features, and quantify changes.

### Treating every line crossing as an intersection

Use grade separation and network attributes where available. If the data lacks them, mark uncertain crossings and avoid claiming fully verified connectivity.

### Using `dissolve` to clean roads

Dissolving can erase segmentation, IDs, class changes, direction, ownership, and other meaningful boundaries. Use it only when the intended output explicitly requires aggregation, and specify how attributes are aggregated.

### Losing identifiers during splitting or exploding

Splitting creates new features. Carry the source ID to each piece, add unique output IDs, and document the operation that created them.

### Ignoring spatial-join multiplicity

An `intersects` join can produce multiple records per road. Check match counts, choose a tie-break rule, or split features where the application requires a single area assignment.

### Assuming a successful export means a correct output

Driver limits can alter field names, types, geometry, or CRS. Reopen the file and validate the delivered artifact.

## Validation and acceptance checks

Run checks before and after processing. Establish tolerances and expected counts for the specific dataset rather than treating a single universal threshold as correct.

### Geometry checks

- No unexpected null or empty geometries.
- Geometry types are appropriate for the intended layer.
- Invalid geometries are absent or documented.
- Repairs did not create unexpected geometry types.
- No unexplained loss of features.
- Geometry changes are within documented expectations.

### Attribute checks

- Required fields exist with expected types.
- IDs are non-null and unique where required.
- Source identifiers remain available.
- Standardized values match the documented domain.
- Unmapped and null categories are counted and reported.
- Splits and joins preserve intended source lineage.

### Measurement checks

- Length fields use explicit units.
- Measurements were made in the documented CRS or geodesic method.
- Length values are nonnegative and plausible.
- Total length before and after processing is compared where geometry has not intentionally changed.
- Any length change after repair, snapping, splitting, or filtering is explained.
- Results are not confused between centerline length, route length, carriageway length, and lane length.

### Topology and network checks

When connectivity matters:

- Identify dangling ends and disconnected components.
- Check endpoint proximity using a documented tolerance.
- Detect geometric crossings that are not attributed as at-grade connections.
- Check for gaps, overlaps, and unintended multipart records.
- Confirm direction, access restrictions, bridges, tunnels, and turn rules if routing is required.
- Compare network statistics before and after topology edits.

A geometry-only QA check cannot prove that a network is operationally connected or routable.

### Output checks

- Reopen the delivered file with the intended software or library.
- Confirm layer name, feature count, CRS, field names, geometry type, and key values.
- Recalculate or compare a length summary after reopening.
- Confirm the output is readable and no required fields were truncated or converted.

## Expected outcomes

A successful preparation produces:

- A road layer with a known and appropriate CRS.
- Clear separation between source and standardized attributes.
- Documented feature granularity, identifiers, and any segmentation.
- Measurement fields with explicit units and a stated method.
- Geometry and attribute issues either resolved or clearly reported.
- A reproducible output that has been reopened and checked.
- A concise processing record listing assumptions, exclusions, limitations, and validation results.

## Reporting template

For a completed preparation, report:

- **Input:** source files, layers, and dates where available.
- **Output:** file path, layer name, format, and feature count.
- **CRS:** source CRS, working CRS, and output CRS.
- **Transformations:** filters, repairs, field mappings, segmentation, joins, or deduplication.
- **Measurements:** method, units, and summary totals.
- **Validation:** geometry, attribute, topology, and export checks performed.
- **Exceptions:** unresolved issues, excluded features, ambiguous assignments, and assumptions.
- **Reproducibility:** software versions and important parameters.

## Assumptions to state when requirements are incomplete

Use only as explicit, adjustable defaults:

- The source geometries represent road centerlines unless metadata says otherwise.
- Existing source identifiers are authoritative and should be preserved.
- No features should be removed solely because they are short, duplicate-looking, or outside a presumed road class.
- Roads crossing at different vertical levels are not assumed to connect.
- Lengths are calculated in an appropriate projected CRS unless geodesic measurement is required.
- Spatial attribution rules, snapping tolerances, and segmentation criteria must be specified or reported as assumptions.