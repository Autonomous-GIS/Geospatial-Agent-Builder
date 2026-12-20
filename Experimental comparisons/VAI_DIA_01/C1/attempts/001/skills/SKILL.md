# Python GIS Skill: Land-Cover Data Quality Assessment

## Purpose

Use this skill to assess the quality, consistency, and fitness for use of land-cover data with Python GIS tools. It applies to categorical raster maps, polygon datasets, and comparisons between mapped land cover and independent reference observations.

The assessment should distinguish **data integrity** from **thematic accuracy**:

- **Data integrity** asks whether the dataset is readable, correctly encoded, spatially sound, and internally consistent.
- **Thematic accuracy** asks whether mapped classes agree with an appropriate independent reference.
- A dataset can pass integrity checks and still have poor thematic accuracy. Conversely, a plausible-looking map is not evidence that it is accurate.

Do not claim that land cover is “correct” based only on visual inspection, metadata, or internal consistency checks.

---

## Working Principles

1. **Preserve the source.** Read input data without modifying it. Write derived outputs to a separate location.
2. **Make assumptions explicit.** Record the class legend, valid area, time period, CRS, NoData convention, and reference-data limitations.
3. **Separate errors from warnings.** A missing CRS is generally an error; a high number of small polygons may be a warning or a legitimate feature of the landscape.
4. **Use appropriate comparisons.** Categorical rasters require categorical methods. Do not use continuous-data statistics or bilinear interpolation on class codes.
5. **Respect scale and time.** Reference data should be sufficiently detailed, spatially compatible, and temporally appropriate for the land-cover map.
6. **Report uncertainty.** Accuracy estimates depend on the sampling design and reference labels. Include sample sizes, confidence intervals where possible, and limitations.
7. **Make checks reproducible.** Record software versions, input paths or identifiers, parameters, and outputs.

---

## Recommended Python Tools

Use the tools appropriate to the data and environment:

- **Raster:** `rasterio`, `numpy`, `scipy`
- **Vector:** `geopandas`, `shapely`, `pyproj`
- **Tabular results:** `pandas`
- **Metrics and sampling utilities:** `scikit-learn`, `scipy`
- **Optional:** `xarray`/`rioxarray` for multidimensional or chunked raster workflows; `exactextract` for efficient zonal statistics

Check installed versions when results must be reproducible. Avoid assuming that optional libraries or particular APIs are installed.

---

## Assessment Workflow

### 1. Identify the assessment question

Before running checks, clarify:

- Is the task a general dataset QA review, a thematic accuracy assessment, or both?
- What is the intended use and acceptable map scale or minimum mapping unit?
- What area and time period are in scope?
- What is the authoritative class legend?
- Is there an independent reference dataset?
- Are class codes integers, strings, or a mixture?
- Does the user expect a report, corrected data, diagnostic layers, or all three?

If these details are unavailable, state reasonable assumptions and label the assessment as preliminary.

### 2. Inspect metadata and inventory inputs

For every input, record:

- File path or dataset identifier
- Data type and format
- CRS and coordinate units
- Spatial extent and resolution, if applicable
- Dimensions, band count, and data type, if raster
- Geometry type, feature count, and CRS, if vector
- NoData or null-value convention
- Class codes and legend, when available
- Date, source, and processing history, when known

Do not infer a class legend solely from observed values. For example, code `0` may mean a valid class, background, or NoData depending on the product specification.

---

## Raster Integrity Checks

### Readability, dimensions, and metadata

Verify that the raster opens, has the expected number of bands, and has plausible dimensions, transform, CRS, resolution, and extent. Check for an absent or unexpected CRS and for invalid or degenerate transforms.

```python
import rasterio

with rasterio.open("landcover.tif") as src:
    print({
        "crs": src.crs,
        "width": src.width,
        "height": src.height,
        "count": src.count,
        "dtype": src.dtypes,
        "nodata": src.nodata,
        "bounds": src.bounds,
        "transform": src.transform,
        "resolution": src.res,
    })
```

A readable file does not guarantee that its metadata are correct. Compare metadata with product documentation or a trusted source when available.

### Class values and NoData

For a categorical raster, check that valid pixel values are consistent with the documented class domain. Distinguish:

- Valid class codes
- NoData
- Masked pixels
- Optional background or outside-area codes

Do not treat NoData as a land-cover class unless the specification explicitly defines it as one.

```python
import numpy as np
import rasterio

allowed_classes = {1, 2, 3, 4, 5}

with rasterio.open("landcover.tif") as src:
    band = src.read(1, masked=True)
    valid = band.compressed()
    observed = set(np.unique(valid).tolist())

unexpected = observed - allowed_classes
missing_observed = allowed_classes - observed

print("Observed classes:", observed)
print("Unexpected values:", unexpected)
print("Allowed but not observed:", missing_observed)
```

An allowed class absent from a particular tile may be normal. Unexpected values require investigation, but may also represent documented codes not included in the initial legend.

For very large rasters, avoid loading the whole raster into memory. Iterate over windows and accumulate counts or value sets.

### NoData and mask checks

Check:

- Whether NoData values lie outside the valid class domain.
- Whether the file’s internal mask and declared NoData value agree.
- Whether unexpected gaps or edge artifacts occur.
- Whether the valid-data footprint matches the intended area.

Be cautious with numeric sentinels such as `0`, `255`, or `-9999`: each can be a legitimate class code in some products.

### Raster alignment

Before pixelwise comparison or overlay, verify that rasters have compatible:

- CRS
- Affine transform and grid origin
- Pixel size
- Width and height
- Extent
- NoData behavior

Matching CRS and resolution alone is insufficient; rasters can still be shifted by part of a pixel.

When resampling a categorical land-cover raster, use **nearest-neighbor** unless a documented alternative is appropriate. Bilinear and cubic methods generate interpolated class values that have no categorical meaning. If grids differ, reproject to a clearly specified target grid and record the operation.

### Spatial plausibility checks

Depending on the application, inspect:

- Valid-data coverage inside the area of interest
- Missing stripes, holes, or edge truncation
- Unexpected class distributions or abrupt changes
- Isolated pixels and small patches
- Patch sizes and connectivity
- Class proportions by administrative unit or ecological region

These are diagnostics, not proof of error. Genuine small features, fragmented habitats, and narrow land-cover types can produce isolated pixels or small polygons.

For patch analysis, document the neighborhood rule: for rasters, 4-neighbor and 8-neighbor connectivity can produce different results.

---

## Vector Integrity Checks

### Schema and geometry

Inspect:

- Geometry type and dimensionality
- CRS
- Feature count
- Required attributes and null values
- Class-code field type and values
- Empty and invalid geometries
- Duplicate features
- Unexpected geometry types in a supposedly uniform layer

```python
import geopandas as gpd

gdf = gpd.read_file("landcover.gpkg")

print(gdf.crs)
print(gdf.geom_type.value_counts(dropna=False))
print(gdf.is_empty.sum(), "empty geometries")
print((~gdf.is_valid).sum(), "invalid geometries")
```

A CRS must not be assigned merely to make software operations run. Use `set_crs` only when the existing coordinate values are already known to use that CRS. Use `to_crs` to transform coordinates from a known CRS.

### Geometry validity and repairs

Invalid geometries can cause overlay, area, and spatial-join failures. If repair is appropriate:

1. Preserve the original geometry.
2. Create a repaired copy using a documented method.
3. Compare feature counts, geometry types, and areas before and after repair.
4. Flag geometries that change substantially or become multipart or collection geometries.
5. Do not silently discard features that fail repair.

Repair methods can change geometry. A “fixed” geometry is not automatically correct.

### Overlaps, gaps, and slivers

Check for:

- Overlapping polygons where the coverage is expected to be mutually exclusive
- Gaps where complete coverage is expected
- Sliver polygons that may result from overlay or digitizing
- Duplicate or coincident features
- Features outside the intended boundary

Interpret results against the product design. Overlap may be valid for multi-theme data or intentionally overlapping features. Gaps may represent water, unclassified area, or excluded land. A sliver threshold should be tied to the intended minimum mapping unit or source scale, not chosen arbitrarily.

### Area calculations

Do not calculate area in a geographic CRS using planar coordinate units. For meaningful area measurements:

- Transform to a suitable equal-area or local projected CRS, or
- Use geodesic area methods where appropriate.

State the CRS and units used. Small area differences can arise from projection, topology repair, precision, or boundary conventions.

---

## Spatial and Temporal Compatibility

Before comparing land-cover datasets, verify:

- They cover the same or explicitly related areas.
- Their CRS and coordinate operations are suitable.
- Their spatial resolution, minimum mapping unit, and boundary detail are compatible.
- Their observation dates are close enough for the intended question.
- Their class definitions and legend versions are comparable.

A disagreement may reflect real land-cover change, different classification definitions, or spatial misalignment—not necessarily a classification error. If dates differ, identify the time interval and avoid treating the comparison as a contemporaneous accuracy assessment unless justified.

---

## Thematic Accuracy Assessment

### Reference data requirements

A defensible accuracy assessment requires reference labels that are:

- Independent of the map production process, where feasible
- Collected or interpreted with an appropriate protocol
- At an appropriate spatial scale
- Temporally compatible with the map
- Sufficiently documented to assess label uncertainty

Reference data are not automatically truth. Report their source, date, positional accuracy, class definitions, and known limitations.

### Sampling design

Choose a probability-based sampling design suited to the objective. Common options include:

- **Simple random sampling:** straightforward but may undersample rare classes.
- **Stratified random sampling:** samples separately by mapped class or other strata; useful for ensuring representation of rare classes.
- **Cluster or spatial sampling:** may reduce field costs but can increase dependence among observations and affect uncertainty estimation.
- **Systematic sampling:** can provide good spatial coverage, but its inference properties depend on the design and implementation.

Define the sampling unit, target population, strata, inclusion probabilities, and sample size before interpretation. Do not select only easy-to-interpret or visually convenient locations and then present the results as an unbiased accuracy estimate.

If sampling is stratified by mapped class, raw sample proportions do not necessarily represent the mapped area. Use design-appropriate weights for area-adjusted estimates.

### Confusion matrix and metrics

Declare matrix orientation explicitly. A common convention is:

- Rows: reference class
- Columns: mapped class

Under this convention:

- **Overall accuracy:** proportion of assessed samples whose mapped and reference labels agree.
- **Producer’s accuracy:** for a reference class, the proportion correctly mapped; related to omission error.
- **User’s accuracy:** for a mapped class, the proportion that is correct according to the reference; related to commission error.
- **Omission error:** `1 - producer’s accuracy`.
- **Commission error:** `1 - user’s accuracy`.

A confusion matrix can be computed as follows:

```python
from sklearn.metrics import confusion_matrix, accuracy_score

labels = [1, 2, 3, 4]
reference = [...]  # one reference label per sampled unit
mapped = [...]     # map label at the same sampled unit

cm = confusion_matrix(reference, mapped, labels=labels)
overall = accuracy_score(reference, mapped)

print("Rows=reference; columns=map")
print(cm)
print("Unweighted overall accuracy:", overall)
```

This code gives an **unweighted sample accuracy**. It is not necessarily an area-adjusted estimate. For stratified or unequal-probability samples, calculate estimates using the design weights and use a variance or confidence-interval method consistent with the sampling design. Do not present unweighted class metrics as area-representative when sample allocation is disproportionate.

Report:

- Matrix orientation and class order
- Sample size overall and by class
- Sampling design and any weights
- Overall and class-specific metrics
- Confidence intervals or uncertainty estimates when feasible
- Treatment of missing, ambiguous, or unresolved reference labels

Avoid relying on overall accuracy alone. It can conceal poor performance for rare or important classes. Additional metrics such as F1 score or kappa may be useful for specific comparisons, but they do not replace clear class-specific accuracy estimates and design-aware inference.

### Reference-label uncertainty

Record ambiguous labels rather than silently forcing them into a class. Depending on the protocol, options include:

- Reinterpretation by a second reviewer
- A documented “uncertain” category
- Exclusion under a predefined rule
- Probabilistic or multi-label reference information

Report how unresolved cases were handled. Excluding difficult cases without disclosure can bias results.

---

## Implementation Guidance

### Use block-wise processing for large rasters

For datasets that do not fit in memory, process raster blocks and accumulate counts, summaries, or diagnostics. Do not call `read()` on a very large raster without considering memory requirements.

```python
from collections import Counter
import rasterio
import numpy as np

counts = Counter()

with rasterio.open("landcover.tif") as src:
    for _, window in src.block_windows(1):
        block = src.read(1, window=window, masked=True)
        values, n = np.unique(block.compressed(), return_counts=True)
        counts.update(dict(zip(values.tolist(), n.tolist())))

print(counts)
```

If blocks are not aligned with the file’s native tiling, use practical window sizes and benchmark performance. Ensure masked and NoData pixels are excluded consistently.

### Maintain consistent class encoding

Create a single explicit mapping between class codes and class names. Validate that the mapping is one-to-one where intended. Do not compare class-code numbers as if their numerical distance represented thematic similarity.

For example, a difference of `5 - 2 = 3` does not imply that two classes are more dissimilar than classes differing by one.

### Handle categorical overlays carefully

For raster-to-raster comparison:

1. Select and document a target grid.
2. Reproject/resample categorical data with nearest-neighbor if needed.
3. Establish a common valid-data mask.
4. Compare only pixels valid in both datasets.
5. Record how edge pixels and partial coverage were handled.

For point reference data, sample the class at the location only if positional accuracy and raster cell semantics justify it. For polygons or plots, define how map labels are assigned to the reference unit, such as majority area, centroid, or a pre-specified sampling rule. Different assignment rules can produce different results.

---

## Common Errors and How to Avoid Them

- **Treating NoData as a class:** check the product specification, mask, and observed values.
- **Assuming `0` means background:** verify the legend and NoData metadata.
- **Assigning an incorrect CRS:** distinguish CRS assignment from coordinate transformation.
- **Comparing shifted grids:** compare full transforms, dimensions, and origins—not just CRS and resolution.
- **Using bilinear or cubic resampling on class codes:** use nearest-neighbor for categorical rasters.
- **Calculating area in degrees:** use an appropriate projected or geodesic method.
- **Interpreting a raw confusion matrix without orientation:** state which axis is reference and which is mapped.
- **Calling unweighted metrics area-adjusted:** account for the sampling design and inclusion probabilities.
- **Using non-independent reference data:** disclose shared sources or training data; dependence can inflate accuracy.
- **Treating temporal change as map error:** examine acquisition dates and likely land-cover changes.
- **Deleting slivers or small patches by default:** define a justified size rule and retain the unmodified source.
- **Repairing geometry without review:** preserve originals and quantify changes.
- **Using visual plausibility as proof:** visual review is useful for screening, not a substitute for independent validation.
- **Reporting only overall accuracy:** include class-specific results and sample sizes.
- **Ignoring class-definition differences:** harmonize legends explicitly or report the comparison as non-equivalent.

---

## Expected Outputs

Produce outputs appropriate to the request. A typical assessment package includes:

1. **Input inventory and metadata summary**
2. **Validation findings**, classified by severity:
   - Error: prevents reliable interpretation or processing
   - Warning: may affect interpretation or needs investigation
   - Informational: descriptive result or expected condition
3. **Class-value and NoData summary**
4. **Spatial integrity findings**, including CRS, extent, alignment, geometry, and coverage checks
5. **Thematic accuracy results**, if suitable independent reference data and a valid sampling design are available
6. **Limitations and assumptions**
7. **Reproducibility information**, including software, parameters, and processing steps
8. **Optional diagnostic maps, tables, or cleaned derivatives**, clearly distinguished from the original data

Do not create or modify a “corrected” dataset unless requested or necessary. If corrections are made, document the rule, affected features or cells, and before/after summaries.

---

## Verification of Results

Verify both the processing and the interpretation.

### Processing checks

- Reopen generated files successfully.
- Confirm output CRS, dimensions, transform, schema, and data types.
- Confirm raster class values remain categorical and within the expected domain.
- Compare output counts or feature counts against expected totals.
- Check that NoData and masks have not been converted into valid classes.
- Confirm that any geometry repairs or reprojections are reflected in metadata and logs.
- Re-run key checks on outputs and compare results with the recorded summary.

### Accuracy checks

- Confirm sample records pair the correct reference and map labels at the same unit or location.
- Confirm class order and matrix orientation.
- Recalculate metrics from the matrix and compare with reported values.
- Confirm weights and uncertainty calculations match the sampling design.
- Check class sample counts, missing labels, and excluded records.
- Verify that reported metrics are not more general than the sample supports.

### Interpretation checks

- Compare findings with product documentation and known spatial or temporal limitations.
- Investigate unexpected class codes, extreme class proportions, and unusual spatial patterns.
- Distinguish confirmed defects from hypotheses requiring expert review.
- State clearly when evidence is insufficient to decide whether a discrepancy is a map error, real change, or reference-data issue.

---

## Reporting Template

Use a concise report with the following sections:

### Summary
- Dataset assessed:
- Intended use:
- Assessment type: integrity / thematic accuracy / both
- Overall conclusion:
- Key limitations:

### Inputs and assumptions
- Data sources and dates:
- CRS and spatial extent:
- Class legend:
- NoData convention:
- Reference data and sampling design:

### Checks and findings
| Check | Result | Severity | Evidence or action |
|---|---|---|---|
| CRS and spatial metadata |  |  |  |
| Class codes and NoData |  |  |  |
| Grid alignment or geometry integrity |  |  |  |
| Coverage and spatial plausibility |  |  |  |
| Reference compatibility |  |  |  |
| Thematic accuracy |  |  |  |

### Accuracy results
Include the confusion matrix, orientation, sample sizes, design weights where applicable, class-specific metrics, uncertainty estimates, and treatment of ambiguous samples.

### Reproducibility
- Software and versions:
- Processing parameters:
- Output files:
- Date and operator or workflow identifier:

### Limitations and recommendations
Separate confirmed issues from matters requiring additional reference data, expert review, or product documentation.

---

## Final Decision Rules

- If metadata, CRS, class encoding, or NoData interpretation is unresolved, report the assessment as **incomplete** rather than drawing strong conclusions.
- If no suitable independent reference data are available, assess integrity and plausibility but do **not** claim thematic accuracy.
- If reference data are temporally or spatially incompatible, explain the limitation and avoid presenting the comparison as definitive accuracy.
- If a dataset passes structural checks, describe it as structurally consistent with the checks performed—not as universally valid or accurate.
- Tie recommendations to the intended use. A map may be adequate for regional screening but unsuitable for parcel-level decisions.