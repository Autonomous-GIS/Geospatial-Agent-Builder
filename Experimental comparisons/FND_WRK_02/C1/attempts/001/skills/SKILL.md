---
name: multi-indicator-spatial-screening
description: Plan, implement, and verify Python GIS workflows that combine multiple spatial indicators into transparent screening scores, classes, or candidate areas.
---

# Multi-indicator spatial screening in Python GIS

## Purpose

Use this skill to design and implement reproducible spatial screening workflows that combine multiple indicators, such as environmental constraints, infrastructure access, hazard, cost, or demographic need, into a map of relative priority or suitability.

The workflow should make the analysis unit, indicator direction, normalization, missing-data policy, weights, constraints, and classification rules explicit. A screening result is a decision-support product—not proof of suitability, causality, or regulatory compliance.

## When to use this skill

Apply this skill when a task requires one or more of the following:

- Ranking locations using several spatial criteria.
- Identifying areas that meet a set of minimum conditions.
- Combining raster or vector indicators into a common score.
- Producing candidate areas for further study.
- Comparing results under alternative weights, thresholds, or assumptions.

First establish what the user means by “screening.” A weighted score, a set of mandatory eligibility rules, and a threshold-based classification answer different questions. Do not conflate them.

## Information to establish before analysis

Ask for missing decisions or state clearly documented defaults for:

1. **Decision and analysis unit:** pixels, parcels, census areas, sites, or another unit.
2. **Study area:** boundary, exclusions, and whether edge effects matter.
3. **Indicators:** source, date, units, spatial resolution, direction of preference, and data quality.
4. **Hard constraints:** places that must be excluded or must satisfy a minimum condition.
5. **Normalization:** thresholds or ranges that map raw values onto a common scale.
6. **Weights:** source, meaning, and whether they should sum to one.
7. **Missing data:** whether all indicators are required, or whether partial coverage is acceptable.
8. **Output:** continuous score, ranked areas, classes, candidate polygons, or some combination.
9. **Decision thresholds:** any score cutoffs and how they were chosen.
10. **Required software versions, coordinate system, and output format.**

If these are unknown, avoid inventing objective-looking thresholds or weights. Use clearly labeled illustrative assumptions, and report how they affect results.

## Core concepts

### Analysis unit and common spatial support

All indicators must refer to a common analysis unit. For raster analysis, align inputs to a common grid: coordinate reference system (CRS), resolution, extent, affine transform, and pixel origin. For vector analysis, choose a consistent unit and define how each indicator is aggregated to it.

A common CRS is not sufficient for raster alignment: two rasters can share a CRS and resolution but have different origins or extents.

### Indicator direction

State whether higher values are preferred:

- **Benefit indicator:** higher is better, such as access or service coverage.
- **Cost/risk indicator:** lower is better, such as travel time, hazard, or cost.
- **Target-range indicator:** values near a specified target are preferred.
- **Threshold indicator:** values either pass or fail a condition.

Do not assume direction from field names alone.

### Normalization

Normalization converts indicators with different units to comparable scales. A common bounded linear transformation is:

- Benefit: \(s_i = \mathrm{clip}((x_i-L_i)/(U_i-L_i), 0, 1)\)
- Cost: \(s_i = \mathrm{clip}((U_i-x_i)/(U_i-L_i), 0, 1)\)

Here \(L_i\) and \(U_i\) are meaningful lower and upper bounds. They may come from policy thresholds, domain knowledge, or a documented reference population. Explain the choice.

Min–max scaling based on observed study-area extrema can be useful for relative ranking, but results may change substantially when the study boundary or outliers change. Do not use it by default when scores need to be comparable across places or time.

Other options include standard scores, quantile ranks, logarithmic transforms, or piecewise functions. Choose based on indicator meaning and the decision question; document the transformation and its limitations. For a target-range indicator, use a function that explicitly rewards proximity to the target rather than reversing the scale.

### Weighted combination

A common additive index is:

\[
S = \sum_{i=1}^{n} w_i s_i,\qquad \sum_i w_i=1,\quad w_i\geq0
\]

It is easy to interpret and audit, but permits trade-offs: a strong score on one criterion can offset a weak score on another. Use it only when that trade-off is acceptable.

Weights represent relative importance, not data quality or certainty. Document their source. If stakeholders or experts provide pairwise comparisons, an approach such as the Analytic Hierarchy Process (AHP) may be used; report the comparison matrix and consistency checks. Do not present weights as objective simply because they are numeric.

Alternatives include:

- **Boolean rules or overlays:** appropriate when every criterion is mandatory.
- **Weighted product or geometric mean:** penalizes low scores more strongly; requires handling zeros carefully.
- **Ordered weighted averaging:** useful when the desired degree of compensation is specified.
- **Rank-based methods:** useful for prioritization when absolute score meaning is not defensible.
- **Pareto screening:** useful when trade-offs should remain visible rather than collapsed into one score.

### Hard constraints versus scored criteria

Keep exclusion rules separate from the weighted score. A protected area exclusion, minimum distance, or legal threshold should generally be represented as an explicit eligibility mask, not as a low weighted score that could be offset by other indicators.

Distinguish:

- **Eligible:** passes required rules and has sufficient data.
- **Score:** relative performance among eligible locations.
- **Class or priority band:** a categorization applied to the score with a stated rule.

### Missing data

NoData is not zero. Treat missingness explicitly. Common policies are:

- **Strict complete-case:** score a unit only when every required indicator is valid.
- **Minimum coverage:** score only when a stated fraction or weighted share of indicators is present.
- **Imputation:** fill missing values using a justified method and report the imputation.
- **Indicator-specific eligibility:** allow missingness for optional criteria while retaining mandatory criteria.

Do not silently renormalize weights over available indicators: it can make scores incomparable across locations. If partial-weight scoring is required, report indicator coverage and make the policy explicit.

## Recommended workflow

1. **Define the question and analysis unit.** Clarify whether the result is a relative ranking, eligibility screen, or classification.
2. **Inspect inputs.** Check CRS, bounds, resolution, units, NoData, dates, geometry validity, and data lineage. Identify duplicate or highly correlated indicators.
3. **Choose a common spatial support.** Select a defensible grid or vector unit based on the coarsest meaningful input and the decision scale.
4. **Prepare indicators.** Reproject, resample, aggregate, or summarize with methods appropriate to each data type.
5. **Apply hard constraints.** Keep eligibility rules separate from scored criteria.
6. **Normalize indicators.** Apply documented direction and bounds. Preserve valid-data masks.
7. **Set and validate weights.** Check that weights are finite, nonnegative, and sum to one, or explicitly normalize them.
8. **Combine indicators.** Apply the selected aggregation and missing-data policy.
9. **Classify or select candidates.** Use documented thresholds, quantiles, or ranking rules. Do not imply natural breaks are policy thresholds.
10. **Run sensitivity and quality checks.** Vary uncertain weights, ranges, resolutions, and thresholds.
11. **Export and document.** Include the score, eligibility, coverage, metadata, assumptions, and processing details needed to reproduce the result.

## Python implementation guidance

Common tools include:

- `geopandas`, `shapely`, `pyproj` for vector data and CRS operations.
- `rasterio` for raster I/O, reprojection, rasterization, and masks.
- `numpy` and `pandas` for numerical processing and tabular summaries.
- `scipy` for selected analysis tasks such as distance transforms.
- `xarray` or `rioxarray` for labeled multidimensional raster workflows.

Use a projected CRS with appropriate units for distance, area, and local analysis. For broad or global studies, select a projection suited to the geographic extent and measurement. Do not calculate planar distances or areas in longitude/latitude unless the method explicitly supports geodesic measurement.

### Raster weighted-overlay pattern

The following example assumes all criteria are continuous, have documented bounds, and use a strict complete-case policy. It aligns each input to a reference raster. For continuous variables, bilinear resampling is typical; use nearest-neighbor for categorical variables. Choose other methods only when appropriate to the data and analysis.

```python
from pathlib import Path

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT

# Each criterion has a source raster, direction, meaningful bounds, and weight.
criteria = [
    {
        "name": "access",
        "path": "access.tif",
        "direction": "benefit",
        "low": 0.0,
        "high": 60.0,
        "weight": 0.40,
        "resampling": Resampling.bilinear,
    },
    {
        "name": "hazard",
        "path": "hazard.tif",
        "direction": "cost",
        "low": 0.0,
        "high": 1.0,
        "weight": 0.35,
        "resampling": Resampling.bilinear,
    },
    {
        "name": "service",
        "path": "service.tif",
        "direction": "benefit",
        "low": 0.0,
        "high": 100.0,
        "weight": 0.25,
        "resampling": Resampling.bilinear,
    },
]

output_path = Path("screening_score.tif")
eligibility_path = Path("screening_eligible.tif")
coverage_path = Path("screening_valid_criteria_count.tif")

weights = np.array([c["weight"] for c in criteria], dtype="float64")
if not np.isfinite(weights).all() or (weights < 0).any():
    raise ValueError("Weights must be finite and nonnegative.")
if not np.isclose(weights.sum(), 1.0):
    raise ValueError("Weights must sum to 1.0, or be explicitly normalized.")

with rasterio.open(criteria[0]["path"]) as ref:
    if ref.crs is None:
        raise ValueError("Reference raster has no CRS.")

    profile = ref.profile.copy()
    height, width = ref.height, ref.width
    transform, crs = ref.transform, ref.crs

    normalized = []
    valid_masks = []

    for c in criteria:
        low, high = float(c["low"]), float(c["high"])
        if not np.isfinite([low, high]).all() or high <= low:
            raise ValueError(f"Invalid normalization bounds for {c['name']}.")

        with rasterio.open(c["path"]) as src:
            if src.crs is None:
                raise ValueError(f"{c['name']} raster has no CRS.")

            # If the source lacks correct NoData metadata, set an explicit
            # src_nodata value from known data semantics before relying on masks.
            with WarpedVRT(
                src,
                crs=crs,
                transform=transform,
                width=width,
                height=height,
                resampling=c["resampling"],
            ) as vrt:
                data = vrt.read(1, masked=True).astype("float64")
                raw = data.filled(np.nan)
                valid = (~np.ma.getmaskarray(data)) & np.isfinite(raw)

        if c["direction"] == "benefit":
            score = (raw - low) / (high - low)
        elif c["direction"] == "cost":
            score = (high - raw) / (high - low)
        else:
            raise ValueError(f"Unsupported direction: {c['direction']}")

        score = np.clip(score, 0.0, 1.0)
        score[~valid] = np.nan

        normalized.append(score)
        valid_masks.append(valid)

    values = np.stack(normalized, axis=0)
    masks = np.stack(valid_masks, axis=0)

    # Strict complete-case policy: every criterion must be valid.
    complete = masks.all(axis=0)
    score = np.sum(values * weights[:, None, None], axis=0)
    score[~complete] = np.nan

    valid_count = masks.sum(axis=0).astype("uint8")

    # Replace this with a separate rasterized constraint mask when needed.
    # eligible = complete & ~excluded
    eligible = complete

    score_nodata = -9999.0
    score_out = np.where(eligible, score, score_nodata).astype("float32")

    score_profile = profile.copy()
    score_profile.update(
        driver="GTiff",
        count=1,
        dtype="float32",
        nodata=score_nodata,
        compress="deflate",
        tiled=True,
    )
    with rasterio.open(output_path, "w", **score_profile) as dst:
        dst.write(score_out, 1)
        dst.set_band_description(1, "Weighted normalized screening score")

    mask_profile = profile.copy()
    mask_profile.update(
        driver="GTiff",
        count=1,
        dtype="uint8",
        nodata=0,
        compress="deflate",
        tiled=True,
    )
    with rasterio.open(eligibility_path, "w", **mask_profile) as dst:
        dst.write(eligible.astype("uint8"), 1)
        dst.set_band_description(1, "Eligible cells: 1=yes, 0=no")

    with rasterio.open(coverage_path, "w", **mask_profile) as dst:
        dst.write(valid_count, 1)
        dst.set_band_description(1, "Number of valid criteria")
```

Implementation notes:

- A source raster without correct NoData metadata may treat placeholder values as real observations. Inspect source semantics before processing.
- `WarpedVRT` aligns data to the reference grid, but it does not decide whether the reference grid is analytically appropriate.
- Use nearest-neighbor for categorical rasters. Bilinear interpolation can create invalid category values. For extensive quantities or class data, use a suitable aggregation method rather than assuming bilinear is correct.
- For hard constraints, reproject vector geometries to the reference CRS and rasterize them to the same grid. Make the `all_touched` choice explicit; the default center-based rule and `all_touched=True` can produce different boundaries.
- For very large rasters, process in windows or use a chunked workflow instead of loading all criteria into memory.
- Record normalization bounds, weights, resampling methods, software versions, input checksums or identifiers, and output NoData conventions.

### Vector-based screening pattern

For parcel, site, or administrative-unit screening:

1. Reproject all geometries to an appropriate projected CRS.
2. Validate and repair invalid geometries only with a documented method; retain the original data for comparison.
3. Use spatial joins, overlays, or zonal statistics to attach indicators to each analysis unit.
4. Choose aggregation rules that match the indicator:
   - Mean or median for appropriate continuous measurements.
   - Sum for quantities that are additive.
   - Area-weighted mean for area-supported values.
   - Proportion or count for categorical observations.
   - Minimum distance or travel time for access indicators.
5. Check overlay outputs for slivers, duplicate matches, and units with no data.
6. Normalize and combine indicators using the same explicit rules as for rasters.

Do not use an unweighted mean of intersecting features where the intended quantity is area-weighted, population-weighted, or otherwise exposure-weighted.

## Classification and candidate selection

A continuous score is often the most informative output. If classes are required, define the rule and its purpose:

- **Fixed thresholds:** interpretable and comparable when thresholds have domain meaning.
- **Quantiles:** distribute locations among classes but do not indicate meaningful score differences.
- **Natural-break methods:** group the observed score distribution; results depend on the input distribution and study area.
- **Top-N or top-percent selection:** useful for prioritization but sensitive to ties, masking, and the selected population.

Document class labels, interval boundaries, treatment of boundary values, and whether thresholds were determined before or after examining the results. Do not describe a class as “suitable” unless the criteria and thresholds support that interpretation.

## Sensitivity, uncertainty, and interpretation

A screening result can be sensitive to weights, normalization bounds, input quality, spatial resolution, and missing-data treatment. At minimum:

- Test plausible alternative weights or solicit scenario weights from stakeholders.
- Test reasonable changes to normalization ranges and decision thresholds.
- Compare results at a second defensible resolution or aggregation scale when scale effects matter.
- Report rank changes, score ranges, or overlap among selected areas across scenarios.
- Identify indicators that dominate the score or are strongly correlated.
- Distinguish uncertainty in input data from uncertainty in analyst choices.

A stable result across reasonable scenarios is more robust, but is not automatically correct. If multiple criteria are highly correlated, the index may unintentionally count the same underlying factor more than once.

## Assumptions to state

Every deliverable should state, as relevant:

- The analysis unit, study boundary, CRS, grid resolution, and grid alignment.
- The temporal reference and source of each indicator.
- Indicator directions, transformations, bounds, weights, and aggregation rule.
- Which conditions are hard exclusions and which are scored.
- Missing-data and NoData policies.
- Resampling, rasterization, and vector aggregation methods.
- Classification or candidate-selection thresholds.
- Known limitations, uncertainty, and intended use.

## Common errors and how to prevent them

- **Combining misaligned rasters:** verify CRS, transform, dimensions, resolution, and origin; reproject to one defined grid.
- **Using inappropriate resampling:** nearest-neighbor for categories; choose continuous-data methods based on the variable’s meaning.
- **Treating NoData as zero:** preserve masks and distinguish missing from a genuine zero.
- **Reversing the meaning of a criterion:** record direction and test the transformation on known values.
- **Using arbitrary min–max bounds:** justify bounds and test sensitivity; distinguish relative scaling from absolute policy thresholds.
- **Mixing incompatible spatial units:** convert units and inspect ranges before normalization.
- **Allowing compensation for mandatory rules:** represent hard constraints as eligibility masks.
- **Silently changing weights by location:** use a declared missing-data policy and report coverage.
- **Using geographic coordinates for planar distance or area:** choose an appropriate projected CRS or geodesic method.
- **Double-counting correlated criteria:** inspect correlations and explain any overlap in the model.
- **Applying thresholds after looking at the map without disclosure:** separate exploratory analysis from final decision rules.
- **Reporting only a colored map:** supply numeric rasters or tables, metadata, legends, and reproducible methods.
- **Interpreting score as probability or causal effect:** use those interpretations only when supported by an appropriate statistical model and validation.

## Verification and quality assurance

Perform checks at input, processing, and output stages.

### Input checks

- Confirm every dataset has a valid CRS, expected extent, units, and plausible value range.
- Confirm dates and geographic coverage are compatible.
- Inspect NoData values, masks, and geometry validity.
- Compare summary statistics with source documentation or known reference values.

### Processing checks

- Confirm weights are finite, nonnegative, and sum to the intended total.
- Confirm normalized valid values are within the expected range, usually `[0, 1]`.
- Test benefit and cost transforms on known low, midpoint, and high values.
- Verify hard exclusions are never eligible, including at rasterized boundaries.
- Compare valid-criteria coverage against the declared missing-data policy.
- Check that aligned rasters have identical dimensions, CRS, and affine transform.
- Inspect intermediate layers and several known locations against source data.

### Output checks

- Confirm the output opens successfully and has the expected CRS, transform, dimensions, data type, and NoData value.
- Verify score minimum and maximum, eligible-cell counts, and class counts are plausible.
- Confirm every scored cell satisfies the eligibility and coverage rules.
- Check that excluded locations have no valid score if the design requires it.
- Recalculate selected sample cells independently from their inputs and weights.
- Visualize score, eligibility, coverage, and each normalized criterion together; inspect boundaries, seams, and unexpected spatial patterns.
- If applicable, compare summary totals or area estimates against an independent calculation.

Where a decision threshold determines selected areas, report the number and area of locations selected and test the effects of reasonable threshold changes.

## Expected outcomes

A well-documented screening workflow should produce:

- A continuous score or clearly defined decision output.
- A separate eligibility or constraint layer when relevant.
- A validity or indicator-coverage layer when missing data matter.
- An optional classification or candidate-selection output with explicit rules.
- Reproducible processing code and metadata.
- A concise explanation of assumptions, limitations, sensitivity, and appropriate interpretation.

The result should support transparent prioritization and follow-up investigation. It should not replace field validation, detailed engineering, legal review, or domain-specific suitability assessment.