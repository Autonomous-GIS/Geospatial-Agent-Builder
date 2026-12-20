# Python GIS Skill: Categorical Raster Mapping

## Purpose

Use this skill to create, transform, analyze, and validate **categorical raster maps** with Python. A categorical raster stores class identifiers—such as land-cover types, habitat classes, soil groups, or suitability zones—rather than continuous measurements.

The skill applies to workflows that:

- Convert vector features or classified observations to rasters.
- Reclassify existing rasters.
- Combine categorical layers.
- Train or apply a classification model.
- Summarize class areas or convert raster classes to polygons.
- Validate and export categorical maps.

The default stack is **Rasterio**, **NumPy**, **GeoPandas**, **Shapely**, and optionally **scikit-learn**. Prefer explicit grid definitions, integer class codes, and documented nodata handling.

---

## Core principles

1. **A category is a label, not a measurement.**  
   Never average class codes or apply continuous interpolation to them. For example, class `3` is not necessarily “more” than class `2`.

2. **A raster grid is defined by more than its resolution.**  
   A grid includes its CRS, transform, width, height, pixel alignment, and extent. Inputs must be aligned before cell-by-cell operations.

3. **Keep nodata distinct from valid classes.**  
   Use a dedicated nodata value or mask. Do not silently treat missing data as class 0 unless 0 is explicitly a valid class.

4. **Preserve the class schema.**  
   Maintain a stable mapping between integer codes and class names, including definitions for unknown or excluded classes.

5. **Make rasterization choices explicit.**  
   Pixel inclusion rules, feature overlap precedence, and boundary behavior can materially change results.

6. **Validate both the data and the map.**  
   Check metadata, class values, spatial alignment, coverage, and—when reference data exist—classification accuracy.

---

## Key concepts

### Categorical values and class schemas

Store categorical raster values as integers, usually a compact type such as `uint8`, `uint16`, or `int16`, depending on the number of classes and chosen nodata code.

Maintain a schema such as:

| Code | Class name | Description |
|---:|---|---|
| 1 | Forest | Tree-dominated cover |
| 2 | Grassland | Herbaceous cover |
| 3 | Water | Open water |
| 255 | NoData | Unmapped or excluded |

A codebook should be saved with the output, for example as a JSON sidecar, project metadata, or a database table. Do not rely on color alone to identify classes.

### NoData, masks, and background

These have different meanings:

- **Valid class:** a known category.
- **NoData:** no valid result is available, or the cell is outside the analysis domain.
- **Background:** a valid, intentional class such as “not a target feature.”

Rasterio exposes raster validity through masks as well as nodata metadata. When possible, use a mask to represent validity and choose a nodata code that cannot collide with a valid class.

### Grid alignment and resampling

For cell-by-cell operations, all rasters must share:

- CRS
- Affine transform
- Width and height
- Pixel origin and alignment

When changing the grid of a categorical raster, use **nearest-neighbor resampling**. Bilinear, cubic, and average resampling create values that do not represent valid categories.

Changing CRS can still change which category occupies a cell, even with nearest-neighbor resampling. Record the target grid and resampling choice.

### Rasterization semantics

Rasterizing vectors requires decisions about:

- **Pixel inclusion:** default behavior generally burns a pixel when its center is inside a geometry. `all_touched=True` includes every touched pixel.
- **Feature precedence:** if geometries overlap, later shapes generally overwrite earlier ones when rasterized in sequence.
- **Geometry validity:** invalid, empty, or unsupported geometries can produce errors or unexpected results.
- **Value field:** use a field containing stable integer class codes, not display labels.

Choose these rules based on the intended meaning of the map and document them.

---

## Select a mapping method

### Reclassification

Use when an existing raster’s values already encode categories or can be mapped to them through explicit rules.

Examples:

- Combining several original codes into a smaller set of classes.
- Converting thresholded values to suitability categories.
- Mapping source labels to a standardized classification system.

Use a lookup table or clearly defined rules. Define behavior for unexpected source values.

### Vector-to-raster conversion

Use when polygon or point features represent mapped classes and a regular raster grid is required.

Specify the target grid, class field, pixel inclusion rule, and overlap precedence. Consider the minimum mapping unit and raster cell size: narrow or small features may disappear or expand during rasterization.

### Supervised classification

Use when reference observations or labeled areas are available and predictors describe the landscape.

Typical models include Random Forest and other tree-based classifiers. They can handle nonlinear relationships and mixed predictor scales, but they still require representative labels, suitable features, and spatially sound validation.

Use spatially separated train and validation data when nearby observations are correlated. Random splits can overstate accuracy.

### Unsupervised classification

Use when labels are absent and clusters are useful as exploratory groups. Clusters are not automatically meaningful thematic classes. Interpret, relabel, and validate them using independent knowledge or reference data before treating them as a finished categorical map.

### Combining categorical rasters

Use explicit rules such as lookup tables, Boolean logic, precedence rules, or a composite class code. Do not add category codes unless the arithmetic has a documented meaning and cannot create ambiguous or invalid combinations.

---

## Recommended workflow

### 1. Clarify the intended map

Before processing, establish:

- Target classes and their definitions.
- Analysis area and intended output resolution.
- Target CRS and grid alignment.
- Source data dates and temporal compatibility.
- Nodata and background meanings.
- Rasterization, overlap, and resampling rules.
- Required output format and validation criteria.

If a requirement is unspecified, choose a defensible default, state it, and make it easy to change.

### 2. Inspect inputs

For raster inputs, inspect CRS, bounds, transform, dimensions, dtype, nodata, masks, and unique values or a representative sample of values.

For vector inputs, inspect CRS, geometry types, validity, empty geometries, relevant class fields, and duplicate or overlapping features.

Do not assume that matching CRS implies matching raster grids.

### 3. Define a target grid

Use one authoritative grid for all output layers. Derive it from a trusted reference raster or construct it from a target CRS, resolution, and extent. Make extent snapping and pixel alignment explicit.

When reprojecting a categorical raster, reproject onto the target grid with nearest-neighbor resampling. If the data already match the target grid, avoid unnecessary reprojection.

### 4. Normalize categories and nodata

Map source values to stable output codes. Decide what to do with unknown codes: fail, map to an explicit “Other” class, or mark them NoData. Do not silently discard them.

Ensure that the chosen output dtype can represent all class codes and the nodata value.

### 5. Create or transform the raster

Use the method appropriate to the source:

- Reclassify with an explicit mapping.
- Rasterize vectors against the defined target grid.
- Classify aligned feature arrays with a trained model.
- Combine layers through explicit categorical logic.

### 6. Validate and export

Check grid metadata, class values, masks, coverage, and output readability. For a predictive map, report validation methods and class-level metrics. Preserve the class schema and processing decisions alongside the raster.

---

## Implementation guidance

### Inspect a raster

```python
import numpy as np
import rasterio

with rasterio.open("input.tif") as src:
    print("CRS:", src.crs)
    print("Bounds:", src.bounds)
    print("Transform:", src.transform)
    print("Size:", src.width, src.height)
    print("Dtype:", src.dtypes[0])
    print("NoData:", src.nodata)

    data = src.read(1)
    valid = src.read_masks(1) > 0

    values, counts = np.unique(data[valid], return_counts=True)
    print("Valid values and counts:", dict(zip(values.tolist(), counts.tolist())))
```

For very large rasters, avoid reading the entire file merely to inspect unique values. Use windowed reads, a sample, or a documented histogram approach.

### Reclassify with an explicit lookup

```python
import numpy as np
import rasterio

lookup = {
    10: 1,  # source code 10 -> output class 1
    20: 1,
    30: 2,
    40: 3,
}

output_nodata = 255

with rasterio.open("source.tif") as src:
    source = src.read(1)
    source_valid = src.read_masks(1) > 0

    result = np.full(source.shape, output_nodata, dtype=np.uint8)

    for old_value, new_value in lookup.items():
        result[source_valid & (source == old_value)] = new_value

    unmapped = source_valid & (result == output_nodata)
    if unmapped.any():
        unknown = np.unique(source[unmapped])
        raise ValueError(f"Unmapped valid source values: {unknown.tolist()}")

    profile = src.profile.copy()
    profile.update(
        driver="GTiff",
        count=1,
        dtype="uint8",
        nodata=output_nodata,
        compress="lzw",
    )

    with rasterio.open("reclassified.tif", "w", **profile) as dst:
        dst.write(result, 1)
```

The output preserves the source grid. If a new grid is required, first warp the source to that grid using nearest-neighbor resampling, then reclassify.

For a large number of classes, consider a vectorized lookup array or a carefully checked `np.isin`/indexing strategy. Confirm that source values are valid indices before using an array indexed by source values.

### Rasterize polygons onto an explicit grid

```python
import numpy as np
import rasterio
from rasterio.features import rasterize

class_field = "class_id"
nodata = 255

with rasterio.open("reference_grid.tif") as ref:
    out_shape = (ref.height, ref.width)
    transform = ref.transform
    crs = ref.crs
    profile = ref.profile.copy()

    # Reproject vectors before this step so they use ref.crs.
    # Resolve overlap precedence before rasterizing.
    shapes = [
        (geom, int(value))
        for geom, value in zip(gdf.geometry, gdf[class_field])
        if geom is not None and not geom.is_empty
    ]

    burned = rasterize(
        shapes=shapes,
        out_shape=out_shape,
        transform=transform,
        fill=nodata,
        dtype="uint8",
        all_touched=False,
    )

    profile.update(
        driver="GTiff",
        count=1,
        dtype="uint8",
        nodata=nodata,
        compress="lzw",
    )

    with rasterio.open("classes.tif", "w", **profile) as dst:
        dst.write(burned, 1)
```

Before rasterizing:

- Reproject the GeoDataFrame to the reference raster CRS.
- Check that class values fit the output dtype and do not equal nodata.
- Decide which feature wins in overlaps. Sort features or dissolve them according to a documented priority rule.
- Use `all_touched=True` only when “any touched cell” is the intended rule; it can enlarge narrow polygons and small features.
- Confirm that the selected grid extent covers the features of interest.

### Align a categorical raster to a target raster

Use a warp when source and target grids differ. For categorical data, set nearest-neighbor resampling and explicitly define the target transform, dimensions, CRS, and nodata behavior. Rasterio’s `reproject` supports this workflow.

Conceptually:

```python
from rasterio.warp import reproject, Resampling

reproject(
    source=source_array,
    destination=destination_array,
    src_transform=src_transform,
    src_crs=src_crs,
    src_nodata=src_nodata,
    dst_transform=target_transform,
    dst_crs=target_crs,
    dst_nodata=dst_nodata,
    resampling=Resampling.nearest,
)
```

Use a validity mask or appropriate nodata values so that missing cells do not become class values. After warping, inspect the output classes and coverage.

### Combine categorical rasters

Use masks and explicit rules. For example, a priority overlay might assign values from a higher-priority raster where it is valid, otherwise use the lower-priority raster:

```python
result = np.full(shape, nodata, dtype=np.uint8)
result[valid_lower] = lower[valid_lower]
result[valid_higher] = higher[valid_higher]
```

This code makes the higher-priority layer win because it is written last. State the precedence rule in output documentation. Check that the rasters have identical grids and that their nodata values are interpreted correctly before combining them.

### Summarize class counts and areas

Cell counts are meaningful only over valid cells. For geographic-coordinate rasters, cells may vary in area with latitude; do not estimate area by multiplying counts by a single constant cell area unless that approximation is justified.

For an equal-area projected grid with square cells of size `resolution` in map units:

```python
valid_values = raster[valid_mask]
classes, counts = np.unique(valid_values, return_counts=True)

cell_area = resolution ** 2
area_by_class = {
    int(cls): int(count) * cell_area
    for cls, count in zip(classes, counts)
}
```

Convert map units to desired area units as appropriate. For non-equal-area projections, geographic grids, or variable-sized cells, calculate per-cell areas or reproject to a suitable equal-area CRS before area reporting. State the CRS, units, and area method.

### Polygonize a categorical raster

Use Rasterio’s `features.shapes` or a GIS polygonization tool when vector output is required. Polygonization can produce many features and large files, especially at fine resolution. Preserve class codes as integer attributes, use the raster mask to exclude NoData, and consider dissolving adjacent polygons with the same class when appropriate.

Polygonized boundaries follow cell edges; they do not recover the original vector geometry.

---

## Classification guidance

For supervised mapping:

1. **Prepare predictors on a common grid.**  
   Use consistent CRS, transform, dimensions, mask, and temporal coverage. Distinguish continuous predictors from categorical predictors. Encode categorical predictors appropriately for the chosen estimator; do not assign arbitrary numeric order and assume it is meaningful.

2. **Prepare labels carefully.**  
   Ensure labels correspond to the intended time period and class definitions. Avoid training samples that include mixed pixels unless the labeling rule explicitly handles them.

3. **Split data to reflect the use case.**  
   Spatial blocks, separated sites, or separated dates often provide more realistic validation than a random split when observations are spatially autocorrelated.

4. **Fit only on training data.**  
   Fit preprocessing and the model on training samples, then apply them to held-out validation data. Avoid leakage from validation labels or full-scene statistics where that would not be available in deployment.

5. **Generate a class map and a validity mask.**  
   Predict only where required predictors are valid. Do not convert missing predictor data into an ordinary class.

6. **Report performance by class.**  
   Overall accuracy alone can hide poor results for rare classes. Include a confusion matrix and per-class precision, recall, or F1 as appropriate. State the reference sampling design and validation split.

For scikit-learn, use a pipeline where practical and specify `random_state` for repeatability. A model’s probability output is not automatically a calibrated confidence estimate; validate calibration before interpreting probabilities as such.

---

## Assumptions to state

A sound deliverable should document, or make explicit in code:

- What each class means and how class codes map to names.
- Which cells are valid, NoData, or background.
- The source and target CRS and grid definition.
- The resampling method used for each input type.
- The rasterization pixel rule and feature overlap precedence.
- The treatment of unknown values, invalid geometries, and missing predictors.
- How class areas were computed and in what units.
- The validation design and any limitations of reference data.
- Whether output represents a single date, a composite period, or a modeled scenario.

If any of these are unknown, do not imply they were verified.

---

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Using bilinear or cubic resampling on classes | Creates invalid intermediate class codes | Use nearest neighbor for categorical rasters |
| Combining rasters with equal CRS but different grids | Cell-by-cell operations compare different locations | Compare transforms, dimensions, and alignment; warp to one target grid |
| Treating nodata as a valid class | Biases summaries, overlays, and model results | Use masks and a separate nodata code |
| Choosing a nodata code already used by a class | Valid cells become indistinguishable from missing cells | Check the class schema and dtype before writing |
| Using `all_touched=True` without considering its effect | Expands narrow features and changes area estimates | Choose the pixel rule deliberately and record it |
| Ignoring overlap precedence when rasterizing | Results depend on feature order | Apply a documented priority, dissolve, or reject overlaps |
| Rasterizing vectors in the wrong CRS | Features are misplaced or outside the output extent | Reproject vectors to the target raster CRS |
| Using a geographic CRS for simple area calculations | Cell areas vary by location | Use per-cell area or a suitable equal-area CRS |
| Randomly splitting nearby training samples | Can overestimate generalization accuracy | Use spatially separated validation when appropriate |
| Averaging class codes | Produces values with no categorical meaning | Use explicit rules, modes, or class-aware methods |
| Silently dropping unknown source codes | Hides data or schema changes | Fail with a report or map them intentionally |
| Assuming a palette defines the classes | Colors may not preserve semantic labels | Store code-to-name metadata separately |
| Writing a raster with an inherited but incorrect profile | Output metadata may not match the array | Update dtype, nodata, count, dimensions, transform, and CRS consistently |
| Polygonizing without masking NoData | Produces polygons for excluded areas | Pass a valid-data mask and inspect the result |

---

## Verification checklist

Run relevant checks before delivering an output:

### Spatial and metadata checks

- Confirm output CRS, transform, width, height, bounds, dtype, and nodata.
- Confirm the output matches the intended target grid exactly.
- Confirm vector inputs were transformed into the raster CRS before rasterization.
- Reopen the written file and compare its metadata with the intended profile.

### Value and mask checks

- List unique valid class values; confirm they are contained in the class schema.
- Confirm no valid class equals the nodata code.
- Check for unexpected unmapped values.
- Check that valid and NoData pixel counts are plausible.
- Inspect whether the map has gaps or coverage outside the expected study area.

### Visual checks

- Render the map with a discrete color map and labeled legend.
- Overlay boundaries, reference points, or source polygons.
- Inspect class boundaries, edges, small features, and areas around nodata.
- Compare representative locations against trusted source data or imagery.

### Quantitative checks

- Compare class counts and proportions with expected ranges or known totals.
- Check rasterized output against vector feature coverage and intended inclusion rules.
- Verify area calculations use appropriate units and cell-area assumptions.
- For predictions, review a confusion matrix and class-level metrics, not just overall accuracy.
- Inspect geographically separate validation regions and known difficult areas.

### Reproducibility checks

- Record software versions, input identifiers, target grid, parameters, class schema, and processing decisions.
- Save a validation summary and, where practical, a small test that checks grid alignment and allowed class values.
- Ensure rerunning the workflow with the same inputs and parameters produces the same categorical values.

---

## Expected outcome

A correct categorical raster deliverable should:

- Use a documented integer class schema.
- Have a defined CRS and grid.
- Preserve categorical meaning through nearest-neighbor resampling and explicit rules.
- Distinguish valid classes from NoData.
- Represent vector overlaps and pixel inclusion behavior intentionally.
- Include reproducible processing details and appropriate validation evidence.
- Be readable by standard GIS software and correctly identified by its metadata and legend.