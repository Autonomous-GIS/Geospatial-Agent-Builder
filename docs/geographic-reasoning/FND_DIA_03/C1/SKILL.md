---
name: socioeconomic-spatial-aggregation
description: Reusable guidance for aggregating socioeconomic statistics to geographic zones with Python, including point, polygon, raster, and tabular data.
---

# Socioeconomic Spatial Aggregation

## Purpose

Use this skill to design, implement, and validate workflows that aggregate socioeconomic observations to geographic reporting zones. It covers counts, totals, rates, means, densities, and related indicators when source and target geographies differ or when records must be assigned spatially.

The central rule is:

> Choose an aggregation method from the meaning and geometry of the data—not merely from the fact that it is spatial.

A spatial operation can be technically valid and still produce a statistically misleading result. Preserve the distinction between observed values, allocated estimates, and derived indicators.

## When to use this skill

Apply these instructions when a task involves one or more of the following:

- Counting or summarizing address, facility, event, or survey-point records within polygons.
- Summarizing small-area statistics into larger or differently shaped zones.
- Converting source-zone counts or totals to target zones.
- Calculating rates, percentages, densities, weighted means, or composite indicators from spatial data.
- Summarizing raster-based population or socioeconomic surfaces by administrative areas.
- Combining tabular statistics with boundary files.
- Comparing socioeconomic statistics across geographies or time periods.

## Core concepts

### Statistical units and spatial units

Distinguish the unit represented by each source record from the unit used for reporting. A census tract total, a household point, and a raster cell represent different statistical units and require different aggregation logic.

Never assume that a source polygon’s statistic is uniform across its area. That assumption is made explicitly by ordinary area-weighted interpolation and may be inappropriate for population, income, employment, or other clustered characteristics.

### Counts, totals, rates, and means

Treat each measure according to its statistical meaning:

- **Counts and totals:** Can often be summed across mutually exclusive units. If source zones must be split across target zones, allocate them using an explicit method.
- **Rates and percentages:** Usually cannot be summed or averaged directly. Aggregate the numerator and denominator separately, then recompute the rate.
- **Means:** Require the underlying weights or sufficient statistics. A simple mean of source-zone means is generally wrong. If available, aggregate sums and sample counts (or the appropriate weights), then divide.
- **Densities:** Aggregate the underlying quantity and its relevant area or population denominator, then recompute.
- **Indexes and model scores:** Check the measure’s definition. Many are not additive and should not be averaged without a justified weighting model.

For a rate defined as \(R = N/D\), aggregate numerator \(N\) and denominator \(D\) independently, then calculate \(R\). Do not average source rates unless the task explicitly requires an unweighted mean of area-level rates.

### Spatial relationships

- **Point in polygon:** Suitable for assigning point records to zones, provided the point represents the intended location and boundary cases are handled.
- **Polygon aggregation:** Suitable for summing values from source zones wholly contained within target zones.
- **Areal interpolation:** Allocates source-zone statistics to target zones based on intersected area, usually assuming uniform distribution within each source zone.
- **Dasymetric interpolation:** Allocates values using ancillary weights such as residential land, building area, population grids, or address counts. This may be more realistic than uniform area weighting when the ancillary data are appropriate.
- **Raster zonal statistics:** Summarizes cell values within target zones. Results depend on cell size, alignment, nodata handling, and how partial cells are treated.
- **Tabular aggregation:** Preferred when records have reliable geographic identifiers and the requested mapping is available as a validated crosswalk. Do not use a spatial join when an authoritative code crosswalk is more appropriate.

### Geographic comparability

Statistics can change meaning when boundaries, definitions, survey methods, or reference periods change. Before comparing zones or years, confirm that:

- Geographic boundaries are consistent or have been harmonized.
- Measure definitions, units, and denominators match.
- Time periods and reference dates are comparable.
- Suppression, imputation, and missing-value conventions are understood.

## Recommended workflow

### 1. Clarify the analytical request

Identify and record:

- Source geography or observation unit.
- Target geography and desired output grain.
- Measure names, units, definitions, and reference periods.
- Whether each measure is a count, total, rate, mean, density, index, or categorical value.
- The intended allocation assumption, if boundaries do not align.
- Whether missing records should mean zero, unknown, suppressed, or not applicable.
- Whether totals should be conserved within the target study area.

If the measure’s meaning or denominator is unclear, pause and resolve it before aggregation.

### 2. Inspect inputs before processing

For each dataset, examine:

- File format, row count, columns, geometry type, and CRS.
- Identifier fields and whether they are unique.
- Nulls, duplicate records, suppressed values, sentinel values, and non-numeric measure values.
- Geometry validity, empty geometries, and overlapping or incomplete coverage.
- Whether source polygons form a non-overlapping partition.
- Whether spatial records and attributes refer to the same reference period.

Do not silently convert suppressed or unavailable values to zero.

### 3. Establish and verify coordinate systems

Use compatible CRSs for spatial operations:

- Reproject both datasets to the same CRS before spatial joins or overlays.
- Use a suitable **equal-area projected CRS** for area calculations and areal allocation.
- Use an appropriate **projected CRS with metric units** for distance or buffering.
- Do not calculate meaningful area shares directly from longitude/latitude coordinates.
- Retain original geometry and CRS metadata where useful; document any reprojection.

A CRS being projected does not automatically make it appropriate. Choose one suitable for the study area and calculation.

### 4. Select the aggregation method

Use the following decision guide:

| Source data | Typical method | Key condition |
|---|---|---|
| Address, event, or facility points | Point-in-polygon assignment, then group by target zone | Define how boundary points and duplicate records are handled |
| Source polygons wholly nested in target polygons | Spatial or code-based assignment, then sum additive measures | Confirm each source zone maps to exactly one target |
| Source polygons crossing target boundaries | Areal or dasymetric interpolation | State and test the allocation assumption |
| Raster surface | Zonal sum, mean, or weighted summary | Choose a cell and partial-cell policy |
| Tabular records with geographic identifiers | Join using a validated crosswalk or matching geographic codes | Confirm code vintage and one-to-one or many-to-one behavior |

### 5. Aggregate and derive indicators

- Aggregate additive measures first.
- Aggregate rate numerators and denominators separately.
- Recompute rates, percentages, densities, and means from the aggregated components.
- Keep missing and suppressed values distinct from genuine zero values.
- Preserve a stable target-zone identifier and one output row per target zone.

### 6. Validate and document results

Check spatial assignment, coverage, totals, value ranges, output grain, and assumptions. Record the method, CRS, source versions, reference dates, exclusions, and validation results.

## Implementation guidance

The examples below use GeoPandas and pandas. Confirm method availability against the installed GeoPandas version; spatial join predicate support and geometry-repair behavior can vary by version.

### Load and inspect spatial data

```python
import geopandas as gpd
import pandas as pd

zones = gpd.read_file("target_zones.gpkg")
points = gpd.read_file("observations.gpkg")

print(zones.shape, zones.crs, zones.geom_type.value_counts(dropna=False))
print(points.shape, points.crs, points.geom_type.value_counts(dropna=False))

assert "zone_id" in zones.columns
assert zones["zone_id"].notna().all()
assert zones["zone_id"].is_unique
assert zones.geometry.notna().all()
assert not zones.geometry.is_empty.any()
```

Check invalid geometries before overlay or area work:

```python
invalid_zones = ~zones.geometry.is_valid
print("Invalid zone geometries:", int(invalid_zones.sum()))
```

Repair invalid geometries only when necessary, and document the repair. Prefer a geometry-repair method supported by the installed stack (such as `make_valid` when available). After repair, inspect geometry types and areas. Do not apply `buffer(0)` as an unexplained universal fix.

### Aggregate point records to polygons

Use a point-in-polygon join when each point should be assigned to a containing target zone:

```python
if points.crs is None or zones.crs is None:
    raise ValueError("Both datasets must have a known CRS.")

points = points.to_crs(zones.crs)

joined = gpd.sjoin(
    points,
    zones[["zone_id", "geometry"]],
    how="left",
    predicate="within",
)

# Investigate records with no matching zone.
unmatched = joined["zone_id"].isna()
print("Unmatched point rows:", int(unmatched.sum()))

# Investigate points matched to multiple zones before aggregating.
match_counts = joined.groupby(level=0)["zone_id"].count()
print("Points with multiple matches:", int((match_counts > 1).sum()))

counts = (
    joined.dropna(subset=["zone_id"])
    .groupby("zone_id")
    .size()
    .rename("record_count")
)

result = zones[["zone_id", "geometry"]].merge(
    counts, on="zone_id", how="left", validate="one_to_one"
)
```

Important considerations:

- `within` commonly excludes points exactly on polygon boundaries. Boundary handling must be intentional.
- A point on a shared border may match zero or multiple zones depending on the predicate and geometry. Do not resolve ties by taking the first row without a documented rule.
- If the point represents an address, use a reliable geocoded address location when available; a facility or event coordinate may not represent the population served.
- Investigate unmatched records. Do not automatically discard them or assign them to the nearest zone.
- For weighted counts, sum the weight field after validating its meaning and completeness.
- Aggregate a mean with a numerator and denominator or explicit weights, not by averaging individual zone means.

Only fill missing group results with zero when the data collection is complete for the study area and the absence of a record truly means zero. Otherwise, retain missing values and explain their meaning.

### Aggregate nested source polygons

If each source polygon belongs wholly to one target polygon, use a validated geographic crosswalk or a spatial relationship to assign source zones. Check that each source ID maps to exactly one target ID, then sum only additive measures.

Do not assume nesting from map appearance alone. Confirm containment, overlaps, gaps, and the geographic vintage of each layer. When a source polygon crosses target boundaries, use an explicit allocation method instead.

### Areal-weighted interpolation

Areal weighting allocates a source-zone value in proportion to the share of its area intersecting each target zone:

\[
\text{allocated value}_{ij}
=
\text{source value}_{i}
\times
\frac{\text{area}(S_i \cap T_j)}{\text{area}(S_i)}
\]

This assumes the source value is uniformly distributed throughout the source polygon. Use it only when that assumption is acceptable or when no better allocation data are available.

```python
import geopandas as gpd
import pandas as pd

def areal_weighted_allocate(
    sources,
    targets,
    source_id,
    target_id,
    value_columns,
    equal_area_crs,
):
    """
    Allocate source polygon values to target polygons by intersection-area share.

    Assumptions:
      - Source polygons are non-overlapping, or overlap is acceptable and understood.
      - Values are additive totals or counts.
      - Uniform distribution within each source polygon is an acceptable assumption.
      - `equal_area_crs` is suitable for the study area.
    """
    required_source = [source_id, *value_columns, "geometry"]
    required_target = [target_id, "geometry"]

    src = sources[required_source].copy()
    tgt = targets[required_target].copy()

    if src[source_id].isna().any() or src[source_id].duplicated().any():
        raise ValueError("Source IDs must be non-null and unique.")
    if tgt[target_id].isna().any() or tgt[target_id].duplicated().any():
        raise ValueError("Target IDs must be non-null and unique.")
    if src.crs is None or tgt.crs is None:
        raise ValueError("Both inputs must have a known CRS.")

    src = src.to_crs(equal_area_crs)
    tgt = tgt.to_crs(equal_area_crs)

    if src.geometry.is_empty.any() or tgt.geometry.is_empty.any():
        raise ValueError("Empty geometries must be investigated before allocation.")
    if (~src.geometry.is_valid).any() or (~tgt.geometry.is_valid).any():
        raise ValueError("Invalid geometries must be investigated before allocation.")

    for col in value_columns:
        src[col] = pd.to_numeric(src[col], errors="raise")
        if src[col].isna().any():
            raise ValueError(f"Missing values in {col}; resolve before allocation.")

    src["_source_area"] = src.geometry.area
    if (src["_source_area"] <= 0).any():
        raise ValueError("Source polygons must have positive area.")

    intersections = gpd.overlay(
        src,
        tgt,
        how="intersection",
        keep_geom_type=True,
    )
    intersections["_intersection_area"] = intersections.geometry.area
    intersections = intersections.loc[
        intersections["_intersection_area"] > 0
    ].copy()

    intersections["_share"] = (
        intersections["_intersection_area"] / intersections["_source_area"]
    )

    # Shares below 1 can indicate partial target coverage or gaps.
    # Shares above 1 can indicate overlapping target polygons or geometry issues.
    source_coverage = intersections.groupby(source_id)["_share"].sum()
    return_columns = [target_id]

    for col in value_columns:
        intersections[f"{col}_allocated"] = (
            intersections[col] * intersections["_share"]
        )
        return_columns.append(f"{col}_allocated")

    allocated = (
        intersections.groupby(target_id, as_index=False)[return_columns[1:]]
        .sum()
    )

    return allocated, source_coverage
```

Use the returned `source_coverage` to examine how much of each source polygon is covered by target zones. A share below 1 may be expected if target zones cover only part of the source area. It may also indicate gaps or incompatible extents. Do not renormalize shares automatically: normalization assigns the full source value across the observed target intersections, which is a different assumption and can overstate values when coverage is incomplete.

For rates, allocate numerator and denominator separately and recompute the rate:

```python
allocated, coverage = areal_weighted_allocate(
    sources=source_stats,
    targets=target_zones,
    source_id="source_id",
    target_id="zone_id",
    value_columns=["households", "households_with_broadband"],
    equal_area_crs="EPSG:6933",  # Example only; select a suitable CRS for the study.
)

allocated["broadband_rate"] = (
    allocated["households_with_broadband_allocated"]
    / allocated["households_allocated"]
)
```

The example CRS is not universally appropriate. Select an equal-area CRS suitable for the actual study region.

### Dasymetric allocation

If an ancillary weight is available, allocate source totals using the proportion of that weight intersecting each target zone rather than the proportion of raw land area. Possible weights include residential building area, address points, land-use classes, or a population grid.

The weight surface must be relevant to the statistic, complete across the intended allocation area, and compatible in date and geography. Report the weighting source and method. Compare results with simple areal weighting when practical. Dasymetric allocation is an estimate, not a direct observation.

### Raster summaries

For raster input, decide whether the desired output is a sum, mean, density, or another summary. Check:

- Raster CRS, resolution, alignment, units, and nodata values.
- Whether cell values represent totals per cell, values per unit area, or intensities.
- Whether partial-cell overlap should be weighted by area.
- Whether the raster’s total over the study area is consistent with a trusted reference.

Use a zonal-statistics library or raster-aware workflow appropriate to the raster type. A plain mean of cell values is not necessarily an area-weighted mean, especially with partial cells, nodata, or varying cell area. For totals, ensure the cell-value units support summation.

### Tabular aggregation and geographic codes

When an authoritative geographic crosswalk or stable zone code exists:

1. Normalize code types and padding rules before joining.
2. Check that each code matches the expected geographic vintage.
3. Validate join cardinality with explicit one-to-one, many-to-one, or one-to-many rules.
4. Count unmatched records and investigate them.
5. Avoid joining on display names where a stable identifier is available.

For pandas merges, use `validate=` where possible:

```python
merged = statistics.merge(
    crosswalk,
    on="source_zone_code",
    how="left",
    validate="many_to_one",
    indicator=True,
)
print(merged["_merge"].value_counts(dropna=False))
```

## Assumptions to state explicitly

At minimum, document:

- The spatial assignment or interpolation method.
- Whether source zones are assumed to be non-overlapping.
- How points on boundaries and unmatched records were handled.
- Whether areal weighting assumes uniform distribution.
- Any ancillary data used for dasymetric weighting and why it is appropriate.
- The CRS used for area or distance calculations.
- How missing, suppressed, and zero values were represented.
- Whether output totals should conserve source totals and the geographic extent over which conservation is expected.
- Any boundary, temporal, or statistical-definition harmonization.

## Common errors and how to avoid them

| Error | Why it matters | Better practice |
|---|---|---|
| Summing rates or percentages | Produces a quantity without a valid interpretation | Aggregate numerators and denominators, then recompute |
| Averaging zone means without weights | Gives equal influence to zones with different populations or sample sizes | Use sums and denominators, or justified weights |
| Calculating area shares in a geographic CRS | Degrees are not equal-area units | Reproject to a suitable equal-area CRS |
| Applying area weighting without stating the uniformity assumption | Can misallocate clustered populations or activities | Use and document a justified method; consider dasymetric weights |
| Filling every missing output with zero | Converts unknown, suppressed, or unmatched information into a false zero | Preserve missingness until its meaning is known |
| Ignoring overlapping source or target polygons | Can duplicate allocations and inflate totals | Check topology and define overlap handling |
| Assigning a border point arbitrarily | Creates unstable or biased counts | Define deterministic boundary rules and report the number affected |
| Using nearest-zone assignment for unmatched points | Can assign records outside the valid study area | Investigate CRS, coverage, geocoding, and boundary issues first |
| Joining on labels or mismatched code vintages | Can create silent omissions or incorrect matches | Use normalized, versioned geographic identifiers |
| Comparing statistics from different boundary vintages without harmonization | Changes may reflect geography rather than socioeconomic change | Harmonize boundaries or clearly limit the comparison |
| Summing raster values with incompatible units | Can produce meaningless totals | Confirm whether cells contain counts, rates, densities, or intensities |
| Treating duplicate records as unique people or households | Inflates totals | Establish the observation unit and deduplication rules |

## Validation and quality assurance

### Structural checks

- Output contains exactly one record per target-zone ID unless a different grain is intended.
- Target IDs are non-null and unique.
- Join and overlay cardinalities match the chosen method.
- Geometry types, CRS, and spatial extent are as expected.
- No unexpected nulls, empty geometries, or invalid geometries remain.

### Assignment and coverage checks

- For point aggregation, report unmatched records and records matching multiple zones.
- For source-polygon aggregation, verify that each source maps to the intended number of targets.
- For areal interpolation, inspect source coverage shares:
  - Shares near 1 are expected when target polygons form a complete, non-overlapping partition of the source extent.
  - Shares below 1 may indicate partial coverage or gaps.
  - Shares above 1 may indicate overlapping targets, invalid geometries, or a CRS/overlay problem.
- Map a sample of assignments and intersections to identify spatial errors that numeric checks may miss.

### Measure checks

- Reconcile additive totals before and after aggregation over the same complete study extent.
- When totals are not conserved, explain why: partial coverage, unmatched observations, exclusions, suppression, rounding, or allocation design.
- Check rates and percentages against plausible bounds and ensure denominators are positive where a rate is reported.
- Check means and densities against expected ranges and units.
- Compare selected zones against source records or an independent calculation.

A conservation check for an additive measure should compare like with like: identical source records, geographic coverage, and missing-value rules. Small differences may result from floating-point arithmetic or rounding; large differences require investigation.

### Sensitivity checks

When results depend on an allocation assumption, compare alternatives where possible:

- Areal-weighted versus dasymetric allocation.
- Different ancillary weighting surfaces.
- Different point boundary rules.
- Different raster partial-cell policies.

Large differences indicate meaningful methodological sensitivity. Report this rather than presenting an allocated estimate as exact.

## Expected outcomes

A successful aggregation should produce:

- One record per intended target zone.
- Clearly named measures with documented units and reference periods.
- Counts and totals aggregated according to their statistical meaning.
- Rates, means, and densities derived from appropriate aggregated components.
- Explicit treatment of missingness, boundaries, unmatched records, and allocation assumptions.
- Validation results sufficient to explain coverage and any discrepancies.

When source units do not align with target units, the output may be an estimate. Label allocated statistics accordingly and do not imply that they were directly observed at the target geography.

## Reporting and reproducibility

Include, at minimum, in the output metadata or accompanying report:

- Source files, versions, and dates.
- Target boundary source and geographic vintage.
- CRS and any reprojection used.
- Aggregation or allocation method.
- Measure definitions, units, and denominator definitions.
- Rules for zeros, missing values, suppression, duplicates, and boundary cases.
- Counts of unmatched or multiply matched records.
- Coverage and conservation checks.
- Known limitations and uncertainty.

Where practical, preserve intermediate crosswalks or allocation tables so another analyst can inspect which source units contributed to each target-zone result.