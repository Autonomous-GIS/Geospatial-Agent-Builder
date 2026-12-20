# Administrative Boundary Reconciliation in Python

## Purpose

Use this skill to compare, align, and document administrative boundary datasets, especially when they differ by source, date, code system, geometry, or administrative hierarchy.

Reconciliation can mean several different things. Establish the intended outcome before modifying data:

- **Record matching:** identify which features in two datasets represent the same administrative unit.
- **Boundary comparison:** quantify geometric agreement for matched units.
- **Boundary harmonization:** produce a consistent geometry set from an authoritative source or agreed rule.
- **Temporal crosswalk:** relate units across boundary vintages, including splits and mergers.
- **Attribute harmonization:** standardize identifiers, names, hierarchy, and other attributes.
- **Data transfer:** allocate counts or measurements from one boundary system to another.

Do not treat these tasks as interchangeable. In particular, a spatial match does not establish legal identity, and an area-weighted crosswalk is not necessarily a valid way to transfer population or other nonuniform data.

## Core principles

1. **Prefer authoritative identifiers and documentation.** Names and geometry are supporting evidence, not substitutes for official codes or legal definitions.
2. **Preserve source data.** Keep original geometries and attributes; create derived fields and outputs separately.
3. **Separate matching from geometry repair.** First determine which units correspond, then decide what geometry should be used.
4. **Use a suitable coordinate reference system (CRS).** Use a projected CRS appropriate to the area for area and distance calculations. Do not calculate planar area or distance in longitude/latitude coordinates.
5. **Make uncertainty visible.** Retain match method, evidence, confidence, and review status rather than silently forcing ambiguous cases.
6. **Do not “fix” topology by default.** Geometry repair, snapping, sliver removal, and boundary replacement can change the meaning of data.
7. **Validate outputs independently.** Successful processing is not proof of correct reconciliation.

## Inputs and assumptions to establish

Before analysis, record:

- Dataset names, providers, download dates, licenses, and stated authoritative status.
- Boundary vintage or effective date, and whether the data is legally defined, statistical, or illustrative.
- Administrative level and hierarchy, such as country → region → district → municipality.
- Identifier fields, code-system version, and any known code changes.
- Geometry type, source CRS, coordinate precision, and expected coverage.
- Whether features should be mutually exclusive and exhaustive within a parent area.
- Intended output: matched records, comparison report, canonical boundaries, crosswalk, or transferred attributes.
- Tolerance policy, if any. Tolerances must be justified for the dataset and task; there is no universal safe tolerance.

A dataset’s apparent completeness or geometric detail does not make it authoritative. When sources disagree on legal boundaries, the correct resolution may require a designated authority or domain expert.

## Recommended workflow

### 1. Inventory and preserve the inputs

Read each dataset without changing its source files. Record feature counts, CRS, geometry types, column names, null rates, and identifier uniqueness. Retain a stable source-row identifier so every output can be traced back to its input.

Check for:

- Missing or duplicate identifiers.
- Duplicate geometries or duplicate records.
- Unexpected administrative levels or mixed feature types.
- Missing, invalid, or empty geometries.
- Unexpected multipart features.
- CRS definitions that are absent or implausible.

Do not assign a CRS with `set_crs` merely to make an operation run. Use it only when the coordinates’ actual CRS is known. Use `to_crs` to transform coordinates between known CRSs.

### 2. Standardize attributes without destroying meaning

Create normalized comparison fields while preserving original values.

Common safe operations include:

- Trimming leading and trailing whitespace.
- Normalizing Unicode consistently.
- Case-folding names for comparisons.
- Converting identifiers to strings to preserve leading zeroes.
- Standardizing known code formatting using a documented rule.

Do not remove punctuation, accents, prefixes, or leading zeroes unless the source’s code specification confirms they are insignificant. Keep the original identifier and name fields.

Names alone are weak identifiers: they can be duplicated, translated, renamed, or spelled differently. Prefer a composite key that includes administrative level and parent identifier where stable official codes are unavailable.

### 3. Match features in descending order of evidence

Use a staged match process and retain the method used for each match.

1. **Stable official identifier:** match on code and code-system version, including hierarchy where required.
2. **Documented code crosswalk:** use an official mapping for changed, retired, split, or merged codes.
3. **Normalized name plus parent and level:** use as a candidate match, not automatic proof.
4. **Spatial candidate generation:** use overlap, containment, or proximity to identify candidates for review.
5. **Manual or authoritative resolution:** required for ambiguous, many-to-many, or legally significant cases.

A spatial join or nearest-neighbor result should generate candidates, not automatically determine identity. Centroids can fall outside concave or multipart polygons and are not reliable identity tests by themselves.

Classify results explicitly, for example:

- `exact_code`
- `official_crosswalk`
- `name_parent_candidate`
- `spatial_candidate`
- `one_to_many`
- `many_to_one`
- `unmatched`
- `manual_review`

### 4. Compare geometry only after matching

For matched units, calculate geometry agreement in a suitable projected CRS. Useful measures include:

- **Intersection area:** area shared by two geometries.
- **Intersection over union (IoU):** intersection area divided by union area.
- **Symmetric-difference area:** area present in either geometry but not both.
- **Relative symmetric difference:** symmetric-difference area divided by union area.
- **Hausdorff distance:** a distance-based measure of the greatest separation between boundaries; sensitive to outliers and should be interpreted carefully.
- **Centroid or representative-point distance:** a supplementary diagnostic, not a sufficient agreement measure.

Interpret metrics in context. Small relative area differences may still be important for narrow corridors, islands, enclaves, or boundary-sensitive applications. A high IoU does not establish that the boundary is legally correct.

### 5. Diagnose topology and coverage

For datasets intended to form a partition, assess:

- Overlaps between sibling polygons.
- Gaps within the expected parent or coverage area.
- Duplicate or coincident features.
- Sliver polygons.
- Child features extending outside their parent.
- Whether dissolving children reproduces the expected parent boundary.

Some overlaps or gaps may be legitimate: coastlines, disputed areas, water, excluded territories, or differences in coverage definitions can all affect topology. Investigate before modifying them.

### 6. Select a reconciliation strategy

Choose and document a strategy suited to the task:

- **Use one source as canonical:** appropriate when an authoritative source and vintage are specified. Preserve the other source as comparison evidence.
- **Keep separate vintages:** appropriate when both datasets are valid for different dates.
- **Create a crosswalk:** appropriate when units split, merge, or change boundaries.
- **Build a new geometry set:** only when there is a defensible, documented rule for combining sources. Record how conflicts were resolved.
- **Repair geometry:** appropriate for invalid geometry that prevents operations, after preserving the original and checking the repair’s effect.
- **Snap or remove slivers:** only with a known precision model or defensible threshold and an explicit review procedure.

Do not combine pieces from different sources merely to maximize visual agreement. Do not independently snap adjacent boundaries unless the goal and method preserve the intended shared-edge topology.

### 7. Create crosswalks for changing boundaries

For old units \(i\) and new units \(j\), intersect their geometries and calculate overlap area \(A_{ij}\). Common area shares are:

- Source share: \(A_{ij} / \text{area}(i)\)
- Target share: \(A_{ij} / \text{area}(j)\)

These measures describe **area overlap only**. Area weighting assumes the quantity being transferred is uniformly distributed within each source unit; this is often unsuitable for population, households, employment, or other unevenly distributed data.

When possible, use a suitable ancillary allocation surface, such as address points, population rasters, building footprints, or parcels, and document how it was applied. Report units with partial coverage and crosswalk rows removed as slivers. Never silently normalize shares to 100% if doing so would conceal missing coverage.

## Python implementation guidance

Typical tools:

- `geopandas` for vector data and spatial operations.
- `shapely` for geometry operations and validation.
- `pyproj` for CRS handling.
- `pandas` for attribute matching, summaries, and crosswalk tables.

Pin and record library versions in reproducible workflows. APIs and geometry-repair behavior can vary across versions.

### Basic inspection

```python
import geopandas as gpd

gdf = gpd.read_file("boundaries.gpkg")

print("CRS:", gdf.crs)
print("Features:", len(gdf))
print("Geometry types:", gdf.geom_type.value_counts(dropna=False))
print("Empty geometries:", gdf.geometry.is_empty.sum())
print("Missing geometries:", gdf.geometry.isna().sum())

if "unit_id" in gdf:
    print("Null IDs:", gdf["unit_id"].isna().sum())
    print("Duplicate IDs:", gdf["unit_id"].duplicated().sum())
```

### Conservative attribute normalization

```python
import unicodedata
import pandas as pd

def normalize_name(value):
    if pd.isna(value):
        return None
    value = unicodedata.normalize("NFC", str(value))
    return " ".join(value.strip().casefold().split())

gdf["unit_id_original"] = gdf["unit_id"]
gdf["unit_id_cmp"] = gdf["unit_id"].astype("string").str.strip()
gdf["name_cmp"] = gdf["unit_name"].map(normalize_name)
```

Do not cast identifiers to integers: that can remove leading zeroes and corrupt code values.

### Geometry validity and repair

Check validity before overlay or intersection. If repair is necessary, preserve the original geometry, use a documented method, and compare the result with the original. In Shapely 2, `shapely.make_valid` is available; repair can change geometry type or produce collections, so inspect the outputs before using them.

```python
import shapely

gdf["geometry_original"] = gdf.geometry
invalid = ~gdf.geometry.is_valid & gdf.geometry.notna()

# Apply only when repair is justified and the installed Shapely version supports it.
gdf.loc[invalid, "geometry"] = gdf.loc[invalid, "geometry"].map(
    shapely.make_valid
)

print("Still invalid:", (~gdf.geometry.is_valid & gdf.geometry.notna()).sum())
print("Geometry types after repair:")
print(gdf.geom_type.value_counts(dropna=False))
```

Do not discard lines or points from geometry collections without checking whether polygonal output is expected and whether the discarded parts matter. Record how repaired outputs differ from their source geometries.

### Projection before measurement

Choose a projected CRS suitable for the geographic area and measurement purpose. For a local study area, use an appropriate national or regional projected CRS. An equal-area projection is generally preferable for area comparisons. For large or multi-zone areas, consider whether one projected CRS is appropriate at all.

```python
if gdf.crs is None:
    raise ValueError("Source CRS is missing; determine it before transforming.")

projected = gdf.to_crs("EPSG:YOUR_SUITABLE_PROJECTED_CRS")
```

Replace the example CRS with one justified for the data. Do not use this placeholder as a literal CRS.

### Geometry comparison metrics

For already matched pairs with aligned identifiers:

```python
def comparison_metrics(geom_a, geom_b):
    if geom_a is None or geom_b is None or geom_a.is_empty or geom_b.is_empty:
        return {"intersection_area": None, "iou": None, "relative_symdiff": None}

    intersection_area = geom_a.intersection(geom_b).area
    union_area = geom_a.union(geom_b).area
    symdiff_area = geom_a.symmetric_difference(geom_b).area

    if union_area == 0:
        return {
            "intersection_area": intersection_area,
            "iou": None,
            "relative_symdiff": None,
        }

    return {
        "intersection_area": intersection_area,
        "iou": intersection_area / union_area,
        "relative_symdiff": symdiff_area / union_area,
    }
```

Run this only after transforming both datasets to the same suitable projected CRS and confirming that each match is between the intended units.

### Area-based crosswalk

Use this for an **area-overlap crosswalk**, not as a universal population-allocation method.

```python
import geopandas as gpd

# old_p and new_p must be in the same suitable projected CRS.
# Both should have valid polygonal geometries and unique source identifiers.
pieces = gpd.overlay(
    old_p[["old_id", "geometry"]],
    new_p[["new_id", "geometry"]],
    how="intersection",
    keep_geom_type=True,
)

pieces["overlap_area"] = pieces.geometry.area

old_area = old_p.set_index("old_id").geometry.area.rename("old_area")
new_area = new_p.set_index("new_id").geometry.area.rename("new_area")

pieces = pieces.join(old_area, on="old_id").join(new_area, on="new_id")
pieces = pieces.loc[pieces["overlap_area"] > 0].copy()

pieces["share_of_old"] = pieces["overlap_area"] / pieces["old_area"]
pieces["share_of_new"] = pieces["overlap_area"] / pieces["new_area"]
```

If applying a sliver threshold, define it in advance, retain excluded intersections for audit, and verify that removal does not materially change coverage or shares. Do not use an arbitrary absolute threshold across datasets of different scale.

## Common errors and how to avoid them

- **Calculating area in a geographic CRS:** transform to an appropriate projected CRS first.
- **Treating codes as numbers:** store identifiers as strings to preserve leading zeroes and formatting.
- **Matching by name alone:** include level and parent context; flag ambiguous matches.
- **Using nearest geometry as proof of identity:** use nearest or spatial joins only to generate candidates.
- **Confusing similar geometries with equivalent units:** verify identifier, level, date, and source definitions.
- **Assuming identical codes have identical meaning across vintages:** confirm code-system versions and official change records.
- **Repairing every geometry automatically:** inspect invalidity and repair effects; keep original geometries.
- **Dropping slivers without review:** small polygons can represent real islands, enclaves, or narrow areas.
- **Using area weights for population without justification:** use population or other relevant ancillary data where available.
- **Ignoring many-to-many relationships:** splits and mergers require an explicit crosswalk, not a forced one-to-one match.
- **Dissolving all features indiscriminately:** group by the intended parent key and preserve hierarchy.
- **Using `set_crs` instead of `to_crs`:** the former labels coordinates; the latter transforms them.
- **Silently filling gaps or overlaps:** diagnose whether they reflect error, legitimate exclusions, or differing coverage definitions.
- **Overwriting input fields or files:** preserve source values and write versioned, traceable outputs.

## Expected outputs

A complete reconciliation commonly produces:

1. **Matched-feature table** with source IDs, target IDs, match method, evidence, confidence, and review status.
2. **Unmatched and ambiguous records** requiring review.
3. **Geometry comparison table** with area, IoU, relative symmetric difference, and any task-relevant distance metrics.
4. **Crosswalk table**, when boundary changes require one, with overlap measures, source and target shares, and allocation method.
5. **Reconciled dataset** with documented source, vintage, geometry choice, and retained provenance fields.
6. **QA report** listing invalid geometries, duplicates, gaps, overlaps, slivers, nulls, coverage differences, and applied repairs.
7. **Processing metadata** including input files, timestamps or checksums where practical, CRS choices, software versions, thresholds, and decisions.

## Verification checklist

Before accepting results, verify:

### Identity and attributes
- Are source and target identifiers unique where expected?
- Are all matches at the intended administrative level and vintage?
- Are duplicates, null keys, and ambiguous matches reported?
- Can every output row be traced to its source records?
- Were leading zeroes and original codes preserved?

### Geometry and CRS
- Do both layers have known, appropriate CRSs?
- Were all measurement operations performed in a suitable projected CRS?
- Are geometries nonempty and valid, or are exceptions explicitly documented?
- Did geometry repair change geometry types, area, or coverage unexpectedly?
- Are multipart features expected and handled consistently?

### Coverage and topology
- Do feature counts and coverage extents make sense for the intended scope?
- For a partition, have overlaps and gaps been assessed?
- Do child boundaries dissolve to the expected parent boundaries, within a stated tolerance?
- Were sliver exclusions and partial coverage reported?
- Were legitimate water, island, enclave, or disputed-area cases reviewed?

### Crosswalk and allocation
- Do source shares and target shares make sense for the declared method?
- Are shares below 0% or unexpectedly above 100%? If so, investigate overlap, duplication, coverage, or area-calculation errors.
- Are unmatched areas visible rather than silently normalized away?
- Is the allocation method appropriate for the data being transferred?
- Were area-based assumptions clearly stated when area weighting was used?

### Independent review
- Inspect maps of unmatched units, large geometry differences, gaps, overlaps, and slivers.
- Review the largest discrepancies and a sample of apparently successful matches.
- Compare aggregate counts, areas, and totals before and after reconciliation.
- Re-run the workflow from the preserved inputs and confirm it produces the same outputs.
- Use jurisdiction-specific acceptance tolerances where available; do not apply a single universal threshold.

A reconciliation is complete only when its matching rules, geometry decisions, unresolved cases, and verification results are documented well enough for another analyst to reproduce and assess the outcome.