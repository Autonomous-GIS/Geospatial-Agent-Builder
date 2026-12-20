# Python GIS Spatial Data Integrity Testing

## Purpose

Use this skill to plan, implement, and verify repeatable integrity tests for vector and raster GIS data using Python. The goal is to detect structural defects, invalid geometries, schema violations, coordinate-reference problems, and spatial-rule violations—without confusing data integrity with positional accuracy or silently modifying source data.

A test result should be reproducible and explain:

- What was tested and against which rule.
- Which records or locations failed.
- The severity and count of failures.
- Any assumptions, tolerances, or limitations.
- Whether data was repaired, and how repairs were verified.

## When to use this skill

Apply it when:

- Ingesting or exporting spatial datasets.
- Validating a data delivery against a schema or specification.
- Checking the results of geoprocessing, conflation, reprojection, or edits.
- Comparing related layers, such as parcels and administrative boundaries.
- Building automated GIS quality-assurance pipelines.
- Investigating unexpected spatial query or overlay results.

Do not treat a passing integrity test as proof that features are correctly located in the real world. Positional accuracy requires suitable reference data and accuracy-specific methods.

## Core principles

1. **Preserve the source.** Read inputs without editing them. Write repairs or normalized data to a separate output.
2. **Make rules explicit.** State the rule, expected geometry type, CRS, units, tolerance, and whether failures are errors or warnings.
3. **Validate assumptions first.** Many apparent geometry failures are actually CRS, unit, schema, or missing-data problems.
4. **Separate detection from repair.** Record the original defect before attempting a fix.
5. **Use the right tolerance.** Tolerances are meaningful only in known units and an appropriate CRS.
6. **Test both individual features and relationships among features.** A geometry can be individually valid yet violate a coverage or network rule.
7. **Keep an auditable report.** Include software versions, input identifiers, test parameters, and counts.

## Common Python tools

- **GeoPandas**: vector data I/O, attributes, spatial joins, and spatial operations.
- **Shapely**: geometry predicates, validity checks, and geometry operations.
- **pyproj**: CRS inspection and transformation support.
- **Rasterio**: raster metadata, masks, windows, and data access.
- **NumPy**: raster value checks and array comparisons.
- **pandas**: schema and attribute validation.

Pin or record library versions for automated pipelines. Spatial behavior and available APIs can vary by version. In particular, Shapely 2 and recent GeoPandas versions differ from older releases in some geometry and spatial-index details.

## Recommended workflow

### 1. Inventory inputs

For every dataset, record:

- Source path or URI and layer name.
- Format and feature or cell count.
- CRS and coordinate units.
- Geometry type or raster band count and data type.
- Attribute schema or raster dimensions, transform, and nodata definition.
- Relevant software versions and processing date.

For file-based vector data, specify the layer explicitly when a container can hold multiple layers. Do not assume the first layer is the intended one.

### 2. Establish the specification

Before testing, determine:

- Required CRS, geometry type, fields, data types, nullability, and key constraints.
- Allowed attribute domains and date ranges.
- Required spatial relationships, such as containment, adjacency, non-overlap, or network connectivity.
- Spatial and numeric tolerances, including their units.
- Expected treatment of empty geometries, null values, multipart features, and boundary cases.

If no formal specification exists, report checks as exploratory diagnostics rather than declaring the data correct.

### 3. Run structural and attribute checks

Check the dataset’s basic structure before expensive spatial operations. A wrong CRS or unexpected geometry type can make later results meaningless.

### 4. Run per-feature geometry checks

Check for null, empty, invalid, unexpected, or implausible geometries. Preserve feature identifiers so failures can be traced to source records.

### 5. Run cross-feature and cross-layer checks

Test the intended spatial rules using a suitable CRS and efficient candidate filtering. Avoid comparing every possible feature pair when a spatial index or spatial join can reduce the candidate set.

### 6. Run raster checks when applicable

Validate raster metadata, masks, and values separately from vector geometry checks.

### 7. Report, verify, and optionally repair

Report findings first. If repair is authorized, write a separate repaired output, record changes, and rerun relevant tests on that output.

## Vector integrity checks

### File loading and initial inspection

```python
import geopandas as gpd

gdf = gpd.read_file("input.gpkg", layer="features")

print("features:", len(gdf))
print("CRS:", gdf.crs)
print("geometry column:", gdf.geometry.name)
print("geometry types:", gdf.geom_type.value_counts(dropna=False))
print("bounds:", gdf.total_bounds)
print("columns:", list(gdf.columns))
```

**Interpretation and cautions**

- `gdf.crs is None` means the CRS is unknown to GeoPandas. Do not infer it solely from coordinate magnitudes.
- Bounds can reveal likely coordinate problems, but are not proof of a particular CRS.
- A dataset may contain mixed geometry types even if its file format allows them.
- Check that the selected geometry column is the intended one.

### CRS and coordinate checks

Verify that:

- The CRS is present and matches the specification.
- The coordinate units are understood.
- Coordinates are plausible for the stated CRS and geographic area.
- Distance and area tests use a suitable CRS.

For distance or area calculations, use an appropriate projected CRS for the region, or a suitable geodesic method. EPSG:4326 coordinates are in angular degrees; a distance of `1` in that CRS is not one metre. Do not use a universal projected CRS for all locations without considering its distortion.

To transform coordinates, use `to_crs` only when the source CRS is known:

```python
projected = gdf.to_crs("EPSG:YOUR_APPROPRIATE_PROJECTED_CRS")
```

`set_crs` assigns or corrects CRS metadata; it does **not** transform coordinate values. Use it only when the coordinates are already in that CRS and the metadata is missing or demonstrably wrong.

**Expected outcome:** the CRS and units are documented, and any transformation is applied from a known source CRS to an explicitly chosen target CRS.

### Null, empty, and unexpected geometries

```python
geom = gdf.geometry

null_mask = geom.isna()
empty_mask = geom.notna() & geom.is_empty
nonempty_mask = geom.notna() & ~geom.is_empty

print("null geometries:", int(null_mask.sum()))
print("empty geometries:", int(empty_mask.sum()))
```

Treat null and empty geometries as distinct conditions. An empty geometry is present but contains no spatial content; a null geometry is missing.

Check geometry types against the specification:

```python
allowed = {"Polygon", "MultiPolygon"}
unexpected_type = ~gdf.geom_type.isin(allowed)
print("unexpected geometry types:", int(unexpected_type.sum()))
```

If the requirement allows either singlepart or multipart polygons, allow both explicitly. Do not silently discard unexpected features.

### Geometry validity

A geometry can be structurally invalid under the geometry model—for example, a polygon ring can self-intersect. Validity is not the same as conformance to a domain rule such as “parcels must not overlap.”

With Shapely 2:

```python
import shapely

nonempty = geom.notna() & ~geom.is_empty
valid_mask = geom.is_valid

invalid_mask = nonempty & ~valid_mask
reasons = shapely.is_valid_reason(geom[invalid_mask].array)

invalid_report = gdf.loc[invalid_mask].copy()
invalid_report["validity_reason"] = reasons
```

If the installed GeoPandas/Shapely version does not expose the same vectorized APIs, use the corresponding per-geometry Shapely methods and record the version.

**Expected outcome:** a count and feature-level report of invalid geometries, with reasons where available. Null and empty geometries should be reported separately.

### Geometry repair

`make_valid` can change geometry type or produce multipart or collection geometries. It is a repair operation, not a neutral validation step.

```python
repaired = gdf.copy()
mask = repaired.geometry.notna() & ~repaired.geometry.is_empty
invalid = mask & ~repaired.geometry.is_valid

repaired.loc[invalid, "geometry"] = (
    repaired.loc[invalid, "geometry"].make_valid()
)
```

After repair:

1. Compare feature counts and identifiers.
2. Check the output geometry types.
3. Recheck validity and emptiness.
4. Compare area, length, bounds, and other relevant properties before and after.
5. Inspect or flag material changes.
6. Save to a new output and retain the original.

Do not automatically extract only polygon parts or discard geometry collections unless the specification explicitly permits that behavior.

### Duplicate and key checks

Check identifiers for missing or duplicate values:

```python
key = "feature_id"

missing_key = gdf[key].isna()
duplicate_key = gdf[key].duplicated(keep=False)

print("missing keys:", int(missing_key.sum()))
print("records with duplicate keys:", int(duplicate_key.sum()))
```

A duplicate attribute key is not the same as a duplicate geometry. If exact geometry duplicates matter, test them separately and define how to handle differing attributes. Geometry equality can be sensitive to coordinate ordering or representation; use a specification-appropriate comparison rather than assuming byte equality means spatial equality.

### Attribute schema and domain checks

Validate required fields, types, nullability, and allowed values.

```python
required = {"feature_id", "class", "geometry"}
missing_fields = required - set(gdf.columns)

allowed_classes = {"A", "B", "C"}
bad_class = ~gdf["class"].isin(allowed_classes) & gdf["class"].notna()
```

For nullable domain fields, test nulls separately. A null value should not be accidentally classified as valid or invalid without an explicit policy.

For numeric ranges:

```python
bad_area_value = (
    gdf["reported_area"].notna()
    & ((gdf["reported_area"] < 0) | (gdf["reported_area"] > 1_000_000))
)
```

Compare a reported area to a computed area only after choosing an appropriate area method and tolerance. The reported value may use a different measurement convention or rounding precision.

### Plausibility checks

Examples include:

- Coordinates within an expected region.
- Positive area or length where required.
- Maximum or minimum feature size.
- Expected feature counts or range of counts.
- Z or M coordinate presence, if required.

These checks identify outliers; they do not prove correctness. Make thresholds domain-specific and mark heuristic thresholds as warnings unless they are part of the specification.

## Spatial relationship checks

### Select a suitable CRS and tolerance

Before using distance, buffer, area, or length:

- Confirm the working CRS.
- Confirm its units and suitability for the area.
- State the tolerance and why it is appropriate.
- Avoid deriving a tolerance merely from floating-point precision.

Small numeric differences can arise from reprojection, precision, or data conversion. A tolerance should represent the rule’s accepted variation, not conceal a substantive defect.

### Point-in-polygon or containment checks

Use a spatial join to identify candidate relationships:

```python
joined = gpd.sjoin(
    points,
    polygons[["polygon_id", "geometry"]],
    how="left",
    predicate="within",
)
```

The predicate is directional. `points within polygons` differs from `polygons contains points`. Points exactly on a polygon boundary may not satisfy `within`; if boundary membership is acceptable, consider `covered_by`/`covers` or an explicit boundary rule, subject to library support.

Check for:

- Points with no matching polygon.
- Points matching more than one polygon where uniqueness is expected.
- Boundary points, which may require a separately defined policy.

Do not assume that an unmatched point is an error if the polygon layer is incomplete or the specification permits outside features.

### Overlap checks for polygons

A valid polygon layer can still contain overlapping features. Define whether overlaps are forbidden, allowed, or allowed only for particular classes.

For large layers, use a spatial index or spatial join to identify candidate pairs before calculating intersections. Exclude self-pairs and avoid double-counting pair `(A, B)` and `(B, A)`. Use a suitable projected CRS for area thresholds.

When calculating overlap area, distinguish:

- Positive-area intersection: overlapping interiors.
- Shared boundary: usually zero-area intersection, potentially valid adjacency.
- Tiny sliver: may be a precision artifact or a real defect; evaluate against an explicit threshold.

A simple spatial join can identify intersecting candidates, but it does not by itself determine overlap area or whether the overlap violates the rule.

### Gaps, coverage, and adjacency

Coverage checks are usually layer-level rules, not single-feature validity checks.

Possible tests include:

- Compare the union of features to an expected study-area boundary.
- Identify holes in the union.
- Identify overlaps between coverage polygons.
- Check that adjacent features share boundaries within a stated tolerance.

For a polygon coverage intended to match a study area, compare the union of the coverage to the expected area and inspect both missing and excess regions. Do not rely solely on comparing feature counts or total areas: different geometries can have the same total area.

Floating-point precision and inconsistent boundaries can create slivers. Report their locations, area, and source features instead of silently snapping or dissolving them.

### Line network checks

Depending on the specification, test:

- Dangles or endpoints that are not connected to another line.
- Self-intersections.
- Duplicate or overlapping segments.
- Connectivity at junctions within a stated tolerance.
- Gaps between expected connected features.
- Direction or flow consistency for directed networks.

A line endpoint being geometrically close to another line does not guarantee network connectivity in the source data model. Some workflows require explicit node creation or snapping. If tolerance-based connectivity is used, record the tolerance and never modify coordinates unless authorized.

## Raster integrity checks

### Metadata checks

Use Rasterio to inspect raster structure:

```python
import rasterio

with rasterio.open("input.tif") as src:
    print("CRS:", src.crs)
    print("width, height:", src.width, src.height)
    print("bands:", src.count)
    print("dtypes:", src.dtypes)
    print("nodata:", src.nodata)
    print("bounds:", src.bounds)
    print("transform:", src.transform)
```

Validate against the specification:

- CRS and units.
- Width, height, band count, and band meanings.
- Data type and expected value range.
- Pixel size, origin, and affine transform.
- Nodata value or mask behavior.
- Expected extent and alignment with related rasters.

Two rasters can have the same CRS and bounds but different pixel alignment. For pixel-by-pixel comparisons, verify dimensions and transforms as well as CRS.

### Nodata, masks, and values

```python
import numpy as np
import rasterio

with rasterio.open("input.tif") as src:
    for band in range(1, src.count + 1):
        arr = src.read(band, masked=True)
        valid = arr.compressed()

        print(
            band,
            "valid cells:", valid.size,
            "masked cells:", int(np.ma.getmaskarray(arr).sum()),
        )

        if valid.size:
            print("min/max:", valid.min(), valid.max())
            print("finite:", bool(np.isfinite(valid).all()))
```

Check:

- Whether masks and nodata declarations agree with expected behavior.
- Whether valid cells contain NaN or infinity where prohibited.
- Whether values fall within expected ranges or allowed classes.
- Whether categorical rasters contain only allowed codes.
- Whether the valid-data footprint matches the expected region.

Do not assume a single numeric nodata value is used correctly. Raster masks can carry additional validity information, and valid data values may collide with a declared nodata value if the dataset was created incorrectly.

### Raster alignment and comparison

For two rasters intended to be aligned, compare:

- CRS.
- Width and height.
- Affine transform.
- Bounds.
- Band count and data type.
- Nodata and mask policies.

Only then perform cell-by-cell comparisons. If grids differ, resampling or reprojection may be required; that changes values and must follow a documented resampling method appropriate to the data (for example, nearest neighbor for categories). Do not treat resampled values as an exact integrity comparison.

## Reporting results

Use structured test results rather than only console messages. A useful result record contains:

| Field | Meaning |
|---|---|
| `test_id` | Stable identifier for the check |
| `dataset` | Input dataset or layer |
| `rule` | Human-readable requirement |
| `status` | `PASS`, `FAIL`, `WARN`, or `NOT_RUN` |
| `failure_count` | Number of violations |
| `severity` | Error, warning, or informational |
| `feature_ids` | Affected IDs, where practical |
| `parameters` | CRS, tolerance, allowed values, and other test settings |
| `details` | Reasons, measurements, or output location |

A report should distinguish:

- **PASS**: the test ran and found no violations under its stated rule.
- **FAIL**: the test ran and found one or more violations.
- **WARN**: a potential issue or heuristic outlier requires review.
- **NOT_RUN**: the test could not be run, with the reason recorded.

Do not mark a test as passed when required metadata is missing or the test was skipped.

## Implementation guidance

### Build small, testable checks

Each check should:

1. Accept a dataset and explicit parameters.
2. Return a structured result and, where useful, a set of failing records.
3. Avoid modifying the input.
4. Handle empty datasets and missing fields deliberately.
5. Record exceptions as test errors or `NOT_RUN`, not as passes.
6. Include units and assumptions in the result.

### Scale checks deliberately

- Inspect metadata and counts before loading very large datasets into memory.
- Use bounding-box filters, spatial indexes, or spatial joins for candidate selection.
- Use chunked or windowed reads for large rasters.
- Avoid pairwise all-to-all comparisons unless the dataset is small.
- Do not simplify or snap geometries solely to improve performance without recording the transformation.

### Preserve traceability

Keep a stable source identifier where available. If there is no suitable identifier, create a run-local row index for diagnostics, but do not present it as a persistent source ID. Store failing records or geometries in a separate QA output when appropriate, with the test ID and failure reason.

## Common errors and how to avoid them

- **Using `set_crs` instead of `to_crs`.** This changes metadata, not coordinates. Confirm the actual source CRS before transforming.
- **Measuring in degrees.** Reproject or use an appropriate geodesic method before interpreting distance or area.
- **Assuming valid geometry means correct GIS data.** Validity does not establish correct attribution, location, adjacency, coverage, or non-overlap.
- **Repairing before recording defects.** Run tests on the source and retain the original results.
- **Silently dropping null, empty, or invalid features.** Report them and follow an explicit policy.
- **Ignoring boundary semantics.** `within`, `contains`, `covers`, and related predicates differ at boundaries.
- **Treating shared polygon boundaries as overlap.** Shared edges are not necessarily positive-area overlaps.
- **Using arbitrary tolerances.** State units and justification, and distinguish measurement tolerance from numerical precision.
- **Comparing rasters by CRS alone.** Verify transform, dimensions, and alignment.
- **Assuming a failed join proves a missing feature.** Check layer coverage, boundary rules, CRS, and join predicate first.
- **Treating a heuristic outlier threshold as a formal requirement.** Label exploratory checks as warnings unless the specification makes them mandatory.
- **Ignoring multipart or geometry-collection outputs after repair.** Recheck types and downstream compatibility.

## Verifying that results are correct

A reliable QA run should be checked at several levels:

1. **Test execution:** Confirm each expected test ran, its parameters were recorded, and failures did not become passes through exception handling.
2. **Count reconciliation:** Compare input counts, excluded or skipped records, and output counts. Explain any change.
3. **Feature-level review:** Inspect a sample of failures and a sample of passes, including edge cases such as boundaries and multipart geometries.
4. **Independent confirmation:** Where possible, verify key results with a second method—for example, compare a spatial join result with a small manual geometry check.
5. **Known-case tests:** Run the checks against synthetic examples with known outcomes: a valid polygon, a self-intersecting polygon, an empty geometry, a point on a boundary, an overlap, and a raster with known nodata cells.
6. **Repair verification:** Rerun the same tests on the repaired output and compare geometry types, feature identifiers, counts, and meaningful measurements.
7. **Output integrity:** Reopen written outputs and repeat essential checks. Successful writing alone does not prove the output retained the expected CRS, schema, geometry, or raster metadata.
8. **Reproducibility:** Record input versions or fingerprints, parameters, software versions, and run time so the report can be reproduced.

A result is credible when the rule is explicit, its assumptions are satisfied, the implementation is tested on known cases, failures are traceable to source features or locations, and independent checks support the interpretation.