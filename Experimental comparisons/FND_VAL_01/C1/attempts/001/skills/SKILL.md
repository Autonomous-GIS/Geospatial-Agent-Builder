# Population Estimate Reconciliation: Python GIS Agent Skill

## Purpose

Reconcile population estimates across sources, dates, demographic categories, and geographic boundaries while preserving the meaning of each dataset and making assumptions explicit.

Reconciliation can mean several different things. First determine which task is required:

1. **Benchmark adjustment:** Make estimates sum to a trusted total or set of control totals.
2. **Geographic harmonization:** Convert estimates from one set of polygons to another.
3. **Demographic reconciliation:** Adjust categories such as age and sex to agree with known margins.
4. **Temporal reconciliation:** Align estimates to a common reference date or period.
5. **Source comparison:** Explain and quantify differences without forcing datasets to agree.

Do not treat these tasks as interchangeable. A method that makes totals match does not establish that the resulting population distribution is accurate.

---

## Operating Principles

- Preserve each source’s reference date, population universe, geography, units, and provenance.
- Identify the intended control total before adjusting estimates.
- Distinguish **conservation of totals** from **accuracy of spatial or demographic allocation**.
- Use the least complex method that satisfies the stated requirements.
- Prefer population-relevant ancillary data over land-area weighting when available and suitable.
- Do not silently discard, clip, impute, or redistribute problematic values.
- Record every adjustment, assumption, parameter, and output check.
- Where data are uncertain, report uncertainty or limitations instead of implying precision.

---

## Core Concepts

### Population universe and reference date

Before comparing sources, check that they refer to the same population concept. Possible differences include:

- Usual residents versus persons present on a reference day
- Total population versus household or residential population
- Institutional populations included or excluded
- Different age definitions or treatment of unknown age
- Census day, mid-year, financial-year, or other reference dates

Two datasets with different universes or dates may not be directly reconcilable. If the difference cannot be resolved, document it and treat the results as an approximation.

### Statistical and geographic controls

A **control total** is a value treated as authoritative for a given geography, date, and population universe. Examples include:

- A national or regional total
- Census counts for larger areas
- Known totals for age or sex groups
- A total for each target polygon

Controls can be nested or overlapping. A national total and several local totals are not simultaneously compatible unless their definitions and boundaries align.

### Geographic harmonization

Geographic boundaries change over time. When source and target polygons differ, population must be transferred using a crosswalk or spatial allocation method. This process is also called **areal interpolation**.

A geographic crosswalk describes how much of a source area overlaps each target area. The selected weights determine how population is distributed.

### Benchmark adjustment

A benchmark adjustment changes estimates so they agree with a control total. A simple proportional adjustment preserves the relative distribution of the original estimates. It does not correct spatial or demographic bias.

### Demographic calibration

Demographic calibration adjusts detailed estimates to match known margins, such as:

- Total population by area
- Population by age group
- Population by sex
- Area totals and age or sex totals simultaneously

Iterative proportional fitting (IPF), also called raking, is a common method when multiple compatible margins must be met.

### Structural zeros

A structural zero represents a combination that is impossible by definition, such as a category that cannot occur in a particular group. It is different from a zero caused by missing data or an estimate rounded to zero. Calibration methods must not assign population to structural-zero cells.

### Integerization

Population counts are usually reported as integers, but allocation and calibration can produce fractional estimates. Keep fractional values during calculation when appropriate; round only at the end if integer counts are required. Rounding individual polygons independently can break totals.

---

## Choose a Method

| Need | Preferred method | Main assumption |
|---|---|---|
| Make one estimate total equal a trusted total | Proportional benchmark adjustment | Original relative distribution is acceptable |
| Make estimates match totals by one category or area | Stratified proportional adjustment | Each stratum’s internal distribution is acceptable |
| Align polygons with only source and target boundaries | Areal interpolation | Population is uniformly distributed within each source polygon |
| Improve allocation within source areas | Dasymetric allocation using ancillary data | The ancillary measure is a useful proxy for population location |
| Meet multiple demographic and geographic margins | IPF/raking | Starting values and constraints are suitable; margins are compatible |
| Align estimates to a different date | Time-series or demographic model | A defensible temporal model and supporting data exist |
| Compare incompatible or uncertain sources | Analysis without forced adjustment | Differences should be described, not concealed |

---

## Recommended Workflow

### 1. Define the reconciliation target

Write down:

- The output geography and geographic vintage
- The output reference date
- The population universe
- The required categories and units
- Which source or sources provide controls
- Whether the output must be integer-valued
- Whether totals must be conserved globally, by source area, by target area, or by demographic group

Clarify whether the task is to adjust the estimates, to allocate them to new geography, or both.

### 2. Inspect and standardize inputs

For each input, document:

- Source name and publication/version
- Geography identifier and boundary vintage
- Reference date and population universe
- Measure and unit
- Whether values are observed, estimated, modeled, or suppressed
- Missing-value and suppression conventions
- Known limitations

Standardize identifiers and column names without losing original fields. Keep raw values available for audit.

### 3. Validate records and geography

Check for:

- Duplicate geography/category records
- Missing or invalid identifiers
- Null, non-finite, negative, or implausible population values
- Invalid, empty, or missing geometries
- Overlapping polygons where polygons should be mutually exclusive
- Gaps, slivers, or incomplete coverage
- Inconsistent coordinate reference systems
- Mismatches between data identifiers and boundary identifiers

Do not interpret a null or suppressed value as zero unless the source documentation explicitly warrants it.

### 4. Resolve time and population-universe differences

If dates or universes differ, decide whether the discrepancy can be addressed using an approved temporal or definitional model. Do not assume that a spatial adjustment resolves a time mismatch.

If no defensible correction is available, retain the difference as a limitation and avoid claiming exact reconciliation.

### 5. Harmonize geography if needed

Choose an allocation method based on the available data and intended accuracy:

- Use area weighting only when no better population-location information exists and the uniform-density assumption is acceptable.
- Use dasymetric or population-weighted allocation when appropriate ancillary data are available.
- Preserve source totals during allocation unless the target extent intentionally covers only part of the source geography.
- Check whether target polygons overlap or fail to cover the intended domain.

### 6. Apply benchmark or demographic calibration

Use a simple factor for a single total, stratified factors for compatible independent strata, or IPF for multiple compatible margins.

Inspect zero-base cases, structural zeros, and incompatible controls before calibrating.

### 7. Handle rounding and reporting

Retain full precision through calculation and calibration. If integer outputs are required, use a documented integerization method and verify that the required margins still hold.

Report both adjusted and original values, or provide a clear adjustment field. Do not overwrite the only copy of source estimates.

### 8. Validate and deliver

Check conservation, margins, geographic coverage, category definitions, and output schema. Include a concise methods and assumptions record with the results.

---

## Methods and Implementation Guidance

### A. Proportional benchmark adjustment

For non-negative estimates \(x_i\) and a trusted total \(T\), calculate:

\[
f = \frac{T}{\sum_i x_i}, \qquad x_i^{*} = f x_i
\]

This makes the adjusted estimates sum to \(T\), preserving the original relative distribution.

Use when:

- A single total is trusted.
- The estimates already have a defensible distribution.
- No evidence supports a more detailed adjustment.

Do not use blindly when:

- The control and estimates cover different populations, dates, or geographies.
- Some source values are missing, negative, or invalid.
- The distribution is known to be biased.
- The estimate total is zero while the control is positive.

```python
import numpy as np
import pandas as pd

def proportional_adjust(values: pd.Series, control_total: float) -> pd.Series:
    values = pd.to_numeric(values, errors="raise")

    if not np.isfinite(control_total) or control_total < 0:
        raise ValueError("Control total must be finite and non-negative.")
    if values.isna().any() or not np.isfinite(values.to_numpy()).all():
        raise ValueError("Estimates contain missing or non-finite values.")
    if (values < 0).any():
        raise ValueError("Negative estimates require investigation.")
    if values.sum() == 0 and control_total > 0:
        raise ValueError("Cannot proportionally scale a zero estimate to a positive control.")
    if values.sum() == 0 and control_total == 0:
        return values.astype(float)

    return values.astype(float) * (control_total / values.sum())
```

For multiple independent strata, calculate a factor separately within each stratum only if each stratum has a valid control and the strata form a compatible partition. A factor by age group, for example, is not necessarily compatible with a separate factor by geography unless both sets of margins are jointly reconciled.

### B. Areal interpolation by overlap area

For source polygon \(s\), target polygon \(t\), source population \(P_s\), and overlap area \(A_{st}\), area-weighted allocation is:

\[
w_{st} = \frac{A_{st}}{A_s}, \qquad
P_{st} = P_s w_{st}
\]

The allocated target population is:

\[
P_t = \sum_s P_{st}
\]

This assumes population is uniformly distributed across each source polygon. That assumption is often poor for large rural areas, water-heavy polygons, industrial areas, parks, and mixed-use regions.

#### GeoPandas implementation

Use a suitable projected coordinate reference system for area calculations. An equal-area CRS is generally appropriate for polygon area. Do not calculate area in longitude/latitude coordinates.

```python
import geopandas as gpd

def area_weighted_allocate(
    source: gpd.GeoDataFrame,
    target: gpd.GeoDataFrame,
    source_id: str,
    target_id: str,
    population_col: str,
    area_crs: str,
    normalize_within_overlap: bool = False,
):
    """
    Allocate source populations to target polygons by polygon overlap area.

    normalize_within_overlap=False:
        Uses overlap_area / source_polygon_area. Source totals are conserved
        only to the extent that target polygons cover the source polygons.

    normalize_within_overlap=True:
        Normalizes overlaps to sum to one for each source polygon. This forces
        each source total into the target domain and is appropriate only when
        the target coverage is intended to receive the entire source total.
    """
    for frame, name in ((source, "source"), (target, "target")):
        if frame.crs is None:
            raise ValueError(f"{name} CRS is missing.")
        if frame.geometry.isna().any() or frame.geometry.is_empty.any():
            raise ValueError(f"{name} contains missing or empty geometries.")

    if source_id not in source or population_col not in source:
        raise ValueError("Source identifier or population column is missing.")
    if target_id not in target:
        raise ValueError("Target identifier is missing.")
    if source[source_id].duplicated().any():
        raise ValueError("Source identifier must be unique for this workflow.")
    if target[target_id].duplicated().any():
        raise ValueError("Target identifier must be unique for this workflow.")

    src = source[[source_id, population_col, "geometry"]].copy()
    tgt = target[[target_id, "geometry"]].copy()

    src[population_col] = src[population_col].astype(float)
    if src[population_col].isna().any():
        raise ValueError("Source population contains missing values.")
    if (src[population_col] < 0).any():
        raise ValueError("Source population contains negative values.")

    src = src.to_crs(area_crs)
    tgt = tgt.to_crs(area_crs)

    # Repair only if appropriate for the data and document the repair.
    # GeoPandas/Shapely versions differ in available geometry-repair APIs.
    if not src.geometry.is_valid.all() or not tgt.geometry.is_valid.all():
        raise ValueError("Invalid geometries found; repair and inspect them first.")

    src["_source_area"] = src.geometry.area
    if (src["_source_area"] <= 0).any():
        raise ValueError("Source contains zero-area or non-area geometries.")

    intersections = gpd.overlay(
        src[[source_id, population_col, "_source_area", "geometry"]],
        tgt[[target_id, "geometry"]],
        how="intersection",
        keep_geom_type=True,
    )
    intersections["_overlap_area"] = intersections.geometry.area
    intersections = intersections[intersections["_overlap_area"] > 0].copy()

    if normalize_within_overlap:
        overlap_total = intersections.groupby(source_id)["_overlap_area"].transform("sum")
        if (overlap_total <= 0).any():
            raise ValueError("At least one source polygon has no target overlap.")
        intersections["_weight"] = intersections["_overlap_area"] / overlap_total
    else:
        intersections["_weight"] = (
            intersections["_overlap_area"] / intersections["_source_area"]
        )

    intersections["_allocated_population"] = (
        intersections[population_col] * intersections["_weight"]
    )

    allocated = (
        intersections.groupby(target_id, as_index=False)["_allocated_population"]
        .sum()
        .rename(columns={"_allocated_population": "population_estimate"})
    )

    source_allocation = (
        intersections.groupby(source_id, as_index=False)["_allocated_population"]
        .sum()
    )

    diagnostics = {
        "source_total": float(src[population_col].sum()),
        "allocated_total": float(intersections["_allocated_population"].sum()),
        "sources_with_no_overlap": sorted(
            set(src[source_id]) - set(intersections[source_id])
        ),
        "source_allocation": source_allocation,
    }
    return allocated, diagnostics
```

**Important:** If target polygons overlap, population may be counted more than once. If targets do not cover the sources fully, area weighting without normalization leaves some source population unallocated. Normalizing overlap weights forces all source population into the covered target area; this may be inappropriate when the omitted area genuinely lies outside the target domain.

### C. Dasymetric or population-weighted allocation

Dasymetric allocation replaces the uniform-density assumption with weights based on ancillary information. Potential inputs include:

- Residential building floor area or dwelling counts
- Residential land-use classes
- Address or parcel points
- A population raster
- Household or housing-unit distributions
- Suitably filtered nighttime-light or activity data, with caution

For each source-target intersection, calculate an ancillary weight \(q_{st}\), then normalize within each source:

\[
w_{st} = \frac{q_{st}}{\sum_t q_{st}}, \qquad
P_{st} = P_s w_{st}
\]

The ancillary measure must be spatially allocated consistently to the intersections. For example, a raster proxy should be summarized within each intersection, not merely within each target polygon if source-level conservation is required.

Use dasymetric allocation when the proxy is relevant to where the population lives and its date and coverage are suitable. Document exclusions, such as water or non-residential land. Do not interpret the proxy as a direct population count unless it actually measures population.

Handle zero ancillary weight explicitly:

- If the source population is zero, the allocation may remain zero.
- If the source population is positive but all proxy weights are zero, stop and investigate.
- Do not silently fall back to area weighting unless that fallback is documented and marked.

### D. Iterative proportional fitting (IPF/raking)

IPF adjusts a non-negative seed table so that its margins match compatible controls. For example, an area-by-age table can be adjusted to match:

- Population totals by area, and
- Population totals by age group.

IPF is suitable when:

- Seed cells provide a plausible initial distribution.
- Control margins refer to the same population universe and date.
- Margins are mutually consistent.
- Structural zeros are identified and preserved.

It is not a method for resolving inconsistent control totals. If margins conflict, determine which controls take precedence or revise the controls before fitting.

A typical IPF cycle alternately scales rows and columns:

1. Scale each row to its target row margin.
2. Scale each column to its target column margin.
3. Repeat until all margins are within tolerance or a maximum iteration count is reached.

Check zero rows, zero columns, positive targets with zero seed support, and structural zeros before starting. A positive control cannot be met in a row or column with no eligible seed cells without adding a justified seed allocation or changing the constraints.

Example for a two-dimensional non-negative seed array:

```python
import numpy as np

def ipf_2d(seed, row_targets, col_targets, tol=1e-8, max_iter=10_000):
    x = np.asarray(seed, dtype=float).copy()
    row_targets = np.asarray(row_targets, dtype=float)
    col_targets = np.asarray(col_targets, dtype=float)

    if x.ndim != 2:
        raise ValueError("Seed must be a two-dimensional array.")
    if x.shape != (len(row_targets), len(col_targets)):
        raise ValueError("Seed and margin dimensions do not match.")
    if not np.isfinite(x).all() or not np.isfinite(row_targets).all():
        raise ValueError("Inputs must be finite.")
    if not np.isfinite(col_targets).all():
        raise ValueError("Inputs must be finite.")
    if (x < 0).any() or (row_targets < 0).any() or (col_targets < 0).any():
        raise ValueError("IPF inputs and controls must be non-negative.")
    if not np.isclose(row_targets.sum(), col_targets.sum(), atol=tol, rtol=tol):
        raise ValueError("Row and column controls have inconsistent grand totals.")

    # Scaling a zero margin to zero is straightforward. A positive target with
    # no seed support is not; do not invent support silently.
    if ((row_targets > 0) & (x.sum(axis=1) == 0)).any():
        raise ValueError("Positive row target has no positive seed support.")
    if ((col_targets > 0) & (x.sum(axis=0) == 0)).any():
        raise ValueError("Positive column target has no positive seed support.")

    for _ in range(max_iter):
        row_sums = x.sum(axis=1)
        for i, target in enumerate(row_targets):
            if target == 0:
                x[i, :] = 0
            elif row_sums[i] > 0:
                x[i, :] *= target / row_sums[i]

        col_sums = x.sum(axis=0)
        for j, target in enumerate(col_targets):
            if target == 0:
                x[:, j] = 0
            elif col_sums[j] > 0:
                x[:, j] *= target / col_sums[j]

        row_error = np.max(np.abs(x.sum(axis=1) - row_targets))
        col_error = np.max(np.abs(x.sum(axis=0) - col_targets))
        if max(row_error, col_error) <= tol:
            return x

    raise RuntimeError("IPF did not converge within max_iter.")
```

This minimal function is not a complete solution for arbitrary structural-zero patterns or many overlapping margins. For those cases, use a tested calibration implementation or formulate a constrained optimization problem, then independently verify all controls and constraints.

### E. Temporal reconciliation

Estimates from different dates may be aligned using a suitable model, but the choice depends on the data and the period:

- Linear or compound interpolation can be reasonable over short intervals with stable trends.
- Component methods may be needed when births, deaths, migration, and age structure materially affect change.
- Small-area estimates may require controls from larger-area projections or census benchmarks.

Do not apply a generic growth factor without checking whether the population universe, boundary definitions, and trend assumptions are compatible. State the model, interval, inputs, and limitations.

### F. Integerizing calibrated values

If non-integer estimates must be converted to counts, use a controlled rounding method such as largest remainder within the relevant control group:

1. Take the floor of each value.
2. Determine the number of people remaining to reach the control total.
3. Add one to the cells with the largest fractional remainders.
4. Apply any required tie-breaking rule consistently.

Integerization can preserve one total but may not preserve several overlapping margins simultaneously. If multiple integer margins are required, use a method designed for multi-margin integerization and verify every required margin.

---

## Assumptions to State

Document all assumptions that affect results, including:

- A trusted source or control was selected for specified totals.
- Source and control data cover the same population universe.
- Source and target geographies are correctly identified and aligned.
- Area weighting assumes uniform density within source polygons.
- Dasymetric weights are suitable proxies for population distribution.
- Proportional adjustment preserves the original internal distribution.
- IPF margins are compatible and describe the same population.
- Any suppressed, missing, or unknown categories were handled according to source documentation.
- Any temporal adjustment assumes a stated trend or demographic model.
- Rounding follows a stated rule and may affect fine-grained margins.

If an assumption is not supported, explain its effect on the result rather than presenting the output as exact.

---

## Common Errors and Mitigations

| Error | Why it matters | Mitigation |
|---|---|---|
| Comparing different dates or population universes | Apparent disagreement may be definitional, not numerical | Standardize definitions or report the mismatch |
| Using geographic IDs from different vintages | Values may be assigned to the wrong areas | Validate IDs and boundary vintage explicitly |
| Calculating polygon area in geographic coordinates | Area weights may be distorted | Reproject to an appropriate area-measurement CRS |
| Using area weights for highly heterogeneous areas | Can misallocate population substantially | Use suitable residential or population ancillary data, or report the limitation |
| Treating missing or suppressed values as zero | Biases totals and calibration | Preserve status codes and use documented imputation only |
| Silently clipping negative estimates | Hides model or data errors and changes totals | Investigate, document, and use a justified correction |
| Normalizing overlap weights without checking coverage | Forces population into partial target coverage | Compare target coverage to source geography and choose normalization deliberately |
| Ignoring overlapping target polygons | Can double-count population | Validate target topology and resolve overlaps |
| Scaling a zero estimate to a positive control | No defensible distribution exists to scale | Stop and obtain a seed allocation or additional data |
| Applying incompatible controls | No solution can meet all margins | Reconcile control definitions and grand totals first |
| Ignoring structural zeros in IPF | Assigns population to impossible cells or causes failure | Encode structural zeros and use an appropriate method |
| Rounding each polygon independently | Aggregate totals drift | Use controlled rounding after reconciliation |
| Treating conserved totals as proof of accuracy | A mathematically balanced result may be spatially wrong | Conduct external and sensitivity validation |
| Overwriting source estimates | Removes reproducibility and auditability | Keep original, adjusted, and diagnostic fields separately |

---

## Expected Outcomes

A completed reconciliation should produce:

- Population estimates at the requested geography, date, and level of detail
- Documented source and target definitions
- Explicitly stated adjustment or allocation method
- Original and adjusted values, where practical
- A record of controls, factors, crosswalk weights, or calibration settings
- Diagnostics for unmatched geographies, incomplete coverage, and excluded records
- Validation evidence showing which totals and margins were met
- Limitations or uncertainty notes appropriate to the method

An output that matches a control total is not necessarily an accurate estimate for every small area. Report what was controlled and what was modeled.

---

## Verification and Quality Assurance

### Numerical checks

Verify at minimum:

- Input and output values are finite.
- No unexpected negative values exist.
- Totals before and after adjustment are known.
- Every required control total is met within a stated tolerance.
- Source totals are conserved during allocation when conservation is intended.
- Any loss or gain from incomplete coverage is explained.
- Category totals and demographic margins agree with controls.
- Integer totals are exact if integerization is required.

Use a tolerance appropriate to the data precision. For floating-point calculations, compare with both absolute and relative tolerances rather than requiring exact binary equality.

```python
import numpy as np

def check_close(actual, expected, label, atol=1e-6, rtol=1e-9):
    if not np.isclose(actual, expected, atol=atol, rtol=rtol):
        raise AssertionError(
            f"{label} mismatch: actual={actual}, expected={expected}"
        )
```

### Geographic checks

Verify:

- All expected source and target identifiers are represented.
- No target or source features were lost unintentionally.
- Target polygons do not overlap if they are meant to form a partition.
- The target extent covers the intended domain.
- No zero-area or invalid geometries remain.
- Map output uses the intended CRS and boundary vintage.

For a crosswalk, inspect per-source weights. Where full coverage is expected, weights should sum to approximately one for each source. Where coverage is intentionally partial, document the expected sum and the excluded areas.

### Independent checks

Where possible, compare the output to an independent source not used as a control, such as:

- A later census or survey
- Administrative counts
- Housing or address data
- A trusted higher-level total
- A separate population raster or estimate

Treat this as validation, not proof: independent datasets may share biases or differ in definitions.

### Sensitivity checks

Assess whether results change materially when:

- The allocation method changes from area weighting to a plausible ancillary weighting
- A different defensible control source is used
- Geographic coverage or boundary repair changes
- Temporal assumptions vary
- Small or uncertain source values are handled differently

Large changes indicate that the result depends strongly on assumptions. Report this dependence.

---

## Reproducibility and Output Metadata

Save a methods record alongside the output. Include:

- Input filenames, versions, and checksums if available
- Source and target geography IDs and vintages
- CRS used for geometry operations and area calculations
- Population variable, units, universe, and reference date
- Controls and their sources
- Allocation or calibration method and parameters
- Missing, suppressed, invalid, or excluded records and their treatment
- Coverage and conservation diagnostics
- Rounding or integerization method
- Software versions, including Python, GeoPandas, Shapely, pandas, and relevant GIS libraries
- Output creation date and code version

Prefer outputs that retain enough detail for audit, such as a crosswalk table with source ID, target ID, overlap or ancillary weight, and allocated population. Avoid delivering only a final total when the allocation process is material to interpretation.