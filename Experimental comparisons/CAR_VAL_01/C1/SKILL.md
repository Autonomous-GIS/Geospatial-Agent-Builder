# Thematic Map Validation with Python GIS

## Purpose

Use this skill to assess whether a thematic map is **data-correct, spatially sound, faithfully symbolized, and fit for its intended use**. It applies to maps that encode values by area, point, line, or raster—for example, choropleths, proportional symbols, classified rasters, and graduated line maps.

Treat validation as two related tasks:

1. **Validate the map’s inputs and transformations**: data, spatial relationships, classification, and styling rules.
2. **Validate the rendered product**: layout, legend, labels, visual readability, and exported files.

Automated checks can find many defects, but they cannot establish that a map is appropriate for its audience or purpose. Combine code-based tests with visual review and, where relevant, subject-matter review.

---

## Operating principles

- Validate against the map’s **intended purpose, scale, audience, and specification**. Do not assume one universal acceptable threshold.
- Preserve the source data. Run checks on copies or derived frames and record transformations.
- Separate **fatal errors**, **warnings**, and **observations**. A geometry defect may be fatal; a potentially misleading class scheme may require review.
- Make assumptions explicit: expected units, key fields, geometry type, CRS, class breaks, NoData meaning, and whether gaps or overlaps are allowed.
- Test both the values in the source data and the values actually used to draw the map.
- Record the software versions, input paths or identifiers, validation date, rules applied, and results.

---

## Recommended workflow

### 1. Establish the map specification

Before testing, determine:

- What question the map should answer.
- What geographic units or features should appear.
- The thematic variable, its units, and whether it is a count, rate, proportion, index, or category.
- The expected time period and population or denominator, if applicable.
- The intended geographic extent and map scale.
- The classification method and exact class breaks, if specified.
- How missing, suppressed, invalid, and zero values should be represented.
- Expected CRS, output format, and accessibility or publication requirements.

If these details are unavailable, report the gap. Do not silently invent intended behavior.

### 2. Inventory inputs and outputs

Identify the files, layers, tables, style definitions, and map exports involved. Check that:

- The intended layer and fields exist.
- The data and map use the same version and time period.
- A join or filter has not dropped or duplicated features.
- The output being reviewed is the latest intended export.

Inspect metadata where available. For vector data, use GeoPandas; for raster data, use Rasterio; use PyProj to inspect CRS details. File inspection alone does not prove that a map is correct.

### 3. Validate the thematic data

Check schema, identifiers, values, units, missingness, and plausible ranges before interpreting the map.

### 4. Validate spatial data and relationships

Check CRS, geometry validity, coverage, duplicates, and spatial joins as appropriate to the data and intended map.

### 5. Validate classification and symbolization

Confirm that class boundaries cover the intended values, labels match the boundaries, and the rendering uses the intended variable and color or symbol rules.

### 6. Validate the rendered map

Review the full exported map at its intended display or print size. Check legend, labels, visual hierarchy, readability, and whether visual effects could mislead.

### 7. Produce a reproducible report

Record each check, its result, severity, evidence, and recommended action. Re-run validation after corrections and verify the final export, not only an intermediate notebook plot.

---

## Core validation checks

### A. Schema, identifiers, and joins

Verify:

- Required columns exist and have appropriate types.
- Feature identifiers are present, non-null, and unique when uniqueness is expected.
- Join keys use compatible types and formatting.
- Expected records are neither lost nor duplicated by joins.
- The joined map contains the expected geographic units.

A useful join audit compares counts and key sets before and after joining. Check both unmatched map features and unmatched table records. A many-to-one join may be valid; a many-to-many join often signals a data problem unless explicitly intended.

```python
import pandas as pd

def audit_keys(geometries, attributes, key):
    """Return basic key and join coverage diagnostics."""
    return {
        "geometry_rows": len(geometries),
        "attribute_rows": len(attributes),
        "geometry_null_keys": int(geometries[key].isna().sum()),
        "attribute_null_keys": int(attributes[key].isna().sum()),
        "geometry_duplicate_keys": int(geometries[key].duplicated().sum()),
        "attribute_duplicate_keys": int(attributes[key].duplicated().sum()),
        "geometry_keys_without_attributes": int(
            (~geometries[key].isin(attributes[key])).sum()
        ),
        "attribute_keys_without_geometry": int(
            (~attributes[key].isin(geometries[key])).sum()
        ),
    }
```

**Interpretation:** duplicate keys are not automatically errors in a fact table, but they must be reconciled before joining if one row per geographic unit is expected. Compare actual counts with the specification rather than assuming they should match.

### B. Values, units, and missing data

For numeric variables, inspect:

- Data type and conversion failures.
- Null, NaN, infinite, suppressed, and sentinel values.
- Minimum, maximum, quantiles, and frequency distribution.
- Values outside known bounds.
- Whether zero is a valid value or used to encode missingness.
- Whether rates or proportions use the correct numerator, denominator, and scale.
- Whether transformations (per-capita rate, logarithm, normalization) were applied as intended.

Do not replace missing values with zero merely to make classification or plotting succeed. Distinguish **zero**, **not available**, **not applicable**, and **suppressed** where the data allows. Confirm whether the legend explains these cases.

```python
import numpy as np
import pandas as pd

def numeric_summary(series):
    values = pd.to_numeric(series, errors="coerce")
    finite = values[np.isfinite(values)]
    return {
        "rows": len(series),
        "unparseable_or_missing": int(values.isna().sum()),
        "infinite": int(np.isinf(values).sum()),
        "min": None if finite.empty else float(finite.min()),
        "median": None if finite.empty else float(finite.median()),
        "max": None if finite.empty else float(finite.max()),
    }
```

**Interpretation:** plausible ranges depend on the variable, units, period, and domain. Treat an unexpected value as a flag to investigate, not proof of error.

### C. CRS and spatial operations

Check that:

- Each layer has a defined CRS.
- CRS units are appropriate for the operation.
- Layers are transformed—not merely relabeled—when reprojection is required.
- Spatial overlays, distances, buffers, and area calculations use an appropriate projected CRS.
- The map’s display CRS and the analysis CRS are not confused.

GeoPandas `to_crs()` transforms coordinates; assigning a CRS changes metadata and is appropriate only when the coordinates are already known to be in that CRS. Never use CRS assignment to “fix” a layer without verifying its coordinate interpretation.

For area-based calculations, choose a suitable equal-area or otherwise appropriate projected CRS for the region and purpose. A geographic CRS measured in degrees is not suitable for direct planar area or distance calculations.

```python
assert gdf.crs is not None, "Layer CRS is undefined"
print(gdf.crs)
```

### D. Geometry validity and spatial structure

For vector data, check:

- Empty, null, or invalid geometries.
- Unexpected geometry types.
- Duplicate or near-duplicate features.
- Implausible bounds or features far outside the intended extent.
- Polygon gaps or overlaps when a complete, non-overlapping partition is expected.
- Slivers or multipart geometries when they may affect the map.

```python
import geopandas as gpd

def geometry_checks(gdf):
    geom = gdf.geometry
    return {
        "null_geometry": int(geom.isna().sum()),
        "empty_geometry": int(geom.is_empty.sum()),
        "invalid_geometry": int((~geom.is_valid.fillna(False)).sum()),
        "geometry_types": geom.geom_type.value_counts(dropna=False).to_dict(),
        "bounds": None if gdf.empty else tuple(gdf.total_bounds),
    }
```

Geometry repair can change geometry and should not be applied automatically without recording the method and reviewing the result. If repairs are needed, compare feature counts, geometry types, area, and spatial extent before and after. A polygon boundary dataset may legitimately contain gaps or overlaps; validate them only against an explicit coverage expectation.

### E. Spatial joins and geographic assignment

For spatial joins, validate:

- The intended predicate (`within`, `intersects`, `contains`, etc.).
- Whether boundary points can match multiple polygons.
- Whether every input feature should receive a geographic assignment.
- Whether duplicated join results are expected.
- Whether geometries were reprojected to a common CRS first.

For points on polygon boundaries, `intersects` may assign a point to multiple areas. Choose and document a boundary policy rather than arbitrarily keeping the first match.

### F. Classification and legend rules

Check the actual values used for mapping against the class definition:

- Class boundaries are ordered and non-overlapping.
- The first and last classes include the intended data range.
- Boundary inclusivity is defined consistently.
- Every mappable value is assigned to exactly one class.
- Missing or suppressed values have a separate treatment when needed.
- Legend labels, units, and break values match the classification.
- The method named in the legend (for example, quantiles or equal interval) is the method actually used.

For a continuous variable, verify that class counts and distributions are sensible. Quantile classes may have tied values and therefore unequal counts; that is not automatically an error. Natural-break classifications depend on the data and software settings, so save the resulting breaks if reproducibility matters.

For a categorical variable, check that each observed category has a deliberate symbol and a readable label. Do not classify category codes as though they were continuous measurements.

```python
import numpy as np

def classify_values(values, edges):
    """
    Classify numeric values using intervals [edge_i, edge_i+1),
    with the final interval including its upper edge.
    Returns zero-based class indices; NaN for values outside edges or missing.
    """
    edges = np.asarray(edges, dtype=float)
    if len(edges) < 2 or not np.all(np.diff(edges) > 0):
        raise ValueError("Class edges must be strictly increasing")

    x = np.asarray(values, dtype=float)
    out = np.full(x.shape, np.nan)
    valid = np.isfinite(x) & (x >= edges[0]) & (x <= edges[-1])
    idx = np.searchsorted(edges, x[valid], side="right") - 1
    idx = np.minimum(idx, len(edges) - 2)  # include the final upper edge
    out[valid] = idx
    return out
```

Check this interval convention against the mapping library in use: libraries can differ in how they treat values exactly on break boundaries. Test values immediately below, on, and above every break.

### G. Symbology and visual encoding

Verify that:

- The mapped field is the intended field, after all joins and transformations.
- The renderer matches the variable type: sequential schemes for ordered magnitude, diverging schemes for meaningful central values, and qualitative schemes for categories.
- The midpoint of a diverging scheme has a defensible meaning.
- Symbol size, line width, transparency, and outline do not obscure or exaggerate the data.
- NoData, zero, and out-of-range values are visually distinguishable where necessary.
- Colors remain distinguishable at the intended size and medium, including common color-vision deficiencies where relevant.
- The legend accurately reflects symbols, units, class ranges, and missing-data treatment.

A visually attractive palette is not sufficient evidence that the encoding is appropriate. For choropleths, area differences can influence perceived importance; consider whether the variable and geographic units support the intended interpretation.

### H. Raster-specific checks

For raster thematic maps, inspect:

- CRS, transform, extent, dimensions, resolution, band count, and data type.
- NoData value and mask behavior.
- Whether the raster is categorical or continuous.
- Whether resampling was appropriate: nearest-neighbor for categories; a suitable interpolation method for continuous data.
- Whether the classification applies to valid pixels only.
- Whether raster alignment is correct before comparison or overlay.

Use Rasterio to inspect metadata and masks. Confirm that NoData is not accidentally included in statistics or assigned a real class. When comparing rasters, align CRS, grid origin, resolution, extent, and valid-data masks before calculating differences.

### I. Layout and export

Review the final export for:

- Clear title, variable, units, time period, and geographic extent.
- Legible legend, labels, scale bar, and source or attribution notes where required.
- Appropriate north arrow or other orientation information when useful; do not add decorative elements without purpose.
- Adequate contrast and readable text at the target size.
- Clipping, missing tiles, unexpected white areas, rendering artifacts, or stale layers.
- Correct page size, resolution, color mode, and embedded fonts where required.
- A sensible filename and documented output version.

An on-screen notebook plot is not a substitute for reviewing the exported PDF, image, or map package. Inspect the actual deliverable at the size and medium for which it is intended.

---

## Implementation pattern

Use a validation report with structured findings rather than scattered print statements. Each finding should include:

- **Check**: what was tested.
- **Status**: pass, warning, fail, or not assessed.
- **Severity**: fatal, major, minor, or informational.
- **Evidence**: counts, examples, thresholds, or file locations.
- **Action**: what must be corrected or reviewed.

Example:

```python
def finding(check, status, severity, evidence, action=None):
    return {
        "check": check,
        "status": status,
        "severity": severity,
        "evidence": evidence,
        "action": action,
    }

report = []
report.append(finding(
    "Map layer CRS is defined",
    "pass" if gdf.crs is not None else "fail",
    "fatal",
    str(gdf.crs),
    None if gdf.crs is not None else "Define or recover the true source CRS."
))
```

Keep thresholds configurable and tied to the project specification. For example, acceptable missing-value rates, geographic tolerances, or class-count expectations should be parameters—not unexplained constants embedded in code.

A robust implementation should:

1. Load inputs and record their identifiers.
2. Validate required fields and basic types.
3. Run key, value, CRS, and geometry checks.
4. Audit joins and transformations.
5. Recompute or inspect the classification.
6. Inspect the renderer and layout configuration where accessible.
7. Export a machine-readable report (for example, JSON) and a human-readable summary.
8. Save a copy of the final map and validate that exported artifact.

---

## Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Replacing missing values with zero | Makes missing areas look like valid low values | Preserve missingness and give it an explicit treatment |
| Relabeling a CRS instead of transforming coordinates | Places features incorrectly and corrupts measurements | Confirm source CRS; use `to_crs()` for reprojection |
| Measuring area or distance in degrees | Produces invalid or misleading measurements | Use an appropriate projected CRS |
| Joining on non-unique keys | Duplicates features or changes mapped values | Audit key uniqueness and expected join cardinality |
| Using the wrong join predicate | Omits boundary features or creates multiple assignments | Define and test boundary behavior |
| Trusting a legend without checking the renderer | Legend may not match actual breaks or symbols | Compare legend, renderer, and classified values |
| Treating integer codes as continuous measurements | Implies an order or magnitude that may not exist | Confirm whether the field is categorical |
| Including NoData in raster statistics | Distorts ranges and classification | Apply masks and inspect NoData metadata |
| Auto-fixing geometries without review | Repairs can alter topology or area | Record repairs and compare before/after |
| Assessing only the source layer | Export may contain stale, clipped, or differently styled content | Inspect the final rendered deliverable |
| Treating every warning as a failure | Some conditions are valid by design | Interpret findings against the map specification |

---

## Expected outcomes

A completed validation should provide:

- A list of passed, failed, warned, and unassessed checks.
- Evidence for each finding.
- A clear decision about whether the map is ready, needs correction, or requires expert review.
- Identified risks in data coverage, classification, spatial processing, or interpretation.
- A reproducible record of inputs, assumptions, software, transformations, and final output.

Do not report a map as “correct” solely because code ran without errors. State the scope of validation and any checks that could not be performed.

---

## Verifying correctness

Before accepting a result:

1. **Re-run automated checks** on the final data and final map output.
2. **Reconcile expected and actual counts** for features, joins, classes, and NoData.
3. **Test class boundaries** with values below, on, and above every break.
4. **Spot-check mapped features** by comparing source attributes to their rendered class or symbol.
5. **Inspect geographic edge cases**, such as boundary points, multipart features, and extent edges.
6. **Compare the map to an independent reference** where available, such as a trusted dataset, prior approved map, or documented specification.
7. **Review the exported artifact visually** at its target size.
8. **Confirm reproducibility** by recording the final configuration, input versions, and software environment.

When a check cannot establish correctness—for example, when no authoritative source exists for a value—report that limitation rather than implying verification.

---

## Assumptions and boundaries

- The validator can access the relevant data, map configuration, and exported product, or can clearly state which are unavailable.
- The expected geographic coverage, data meaning, and map purpose can be supplied or inferred with documented uncertainty.
- There is no single correct classification or palette for every dataset; suitability depends on the analytical question and audience.
- Automated geometry checks and image checks can identify suspicious cases but may require manual or domain review.
- This skill supports quality assurance; it does not replace statistical review, legal review, privacy review, or subject-matter approval.