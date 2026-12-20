# Python GIS Agent: Categorical Raster Mapping

## Mission and scope
Create, transform, analyze, and quality-check rasters whose cell values are **class labels** (e.g., land cover, soil type, habitat, risk zones). This includes rasterizing vector classes, classifying predictor rasters, reclassifying labels, harmonizing grids, calculating class summaries, and preparing map products. Treat class codes as nominal labels unless a documented ordinal scale explicitly justifies order-sensitive operations.

Do not confuse a categorical map with a continuous-valued raster or a probability stack. A class raster typically has one integer code per valid cell; probabilities/scores are continuous and may require a separate representation.

## Geographic phenomena drive categorical raster workflows

A categorical raster records a *classification of geographic conditions under a specified observation and classification system*, not arbitrary integers on a grid. Before rasterizing, reclassifying or predicting classes, determine what exists geographically: land-cover state, land use, habitat suitability class, soil taxon or legally defined zone. These categories may be hierarchical, temporally changing, uncertain or spatially mixed. Class codes and class boundaries must correspond to their documented meanings rather than numeric proximity.

**Geographic decision sequence:** (1) define the phenomenon, classification ontology and measurement/label provenance; (2) identify minimum mapping unit, source spatial resolution, temporal support and geographic variation (urban mosaics, terrain, coastlines, mixed pixels); (3) choose whether output requires preservation of existing categories, generalized classes, predicted labels or class probabilities; (4) decide which resampling and label sources can preserve the required meaning; (5) implement the grid operation; (6) validate spatial/temporal generalization rather than just pixel codes.

For land-cover change, verify class definitions and source dates across products before interpreting a categorical transition. For habitat or ecological classes, do not treat a sharp classifier boundary as proof of a physical discontinuity. For supervised maps, split testing data by geographically meaningful independent units or blocks where spatial autocorrelation would make random neighboring pixels overoptimistic. **Never turn NoData, unobserved areas or ambiguous mixed pixels into a valid class merely for seamless display.**

## Core concepts and choices
- **Class schema / legend:** stable integer codes mapped to class names, colors, and definitions. Keep code `0` only if it is a real class; otherwise reserve a distinct NoData value or use a validity mask. Never infer the legend from incidental numeric order.
- **Grid:** CRS, affine transform, width, height, pixel size, alignment, and extent jointly define where cells lie. Matching CRS alone does not mean two rasters share a grid.
- **NoData / validity mask:** missing or excluded cells are not a class. Carry the mask deliberately through every operation; never let a NoData sentinel become an ordinary class during remapping or statistics.
- **Rasterization:** transfer vector labels to a target grid. Pixel-center inclusion is the usual default; `all_touched=True` assigns every intersected cell and tends to expand narrow/small features. Overlaps require an explicit precedence/merge rule.
- **Resampling:** for categorical reprojection or grid changes use nearest-neighbor when preserving a sampled label is the goal. For aggregation to a coarser grid, use mode only when the question is explicitly the most common class per output cell; it changes composition and needs a tie rule. Never use bilinear/cubic interpolation on class codes.
- **Classification:** supervised methods learn from labeled samples; unsupervised methods cluster features and require interpretation/relabeling; rule-based classification applies explicit decision thresholds. Choose based on label availability, class separability, interpretability, sample size, and intended generalization.
- **Thematic accuracy:** evaluate labels against independent, higher-quality reference data. A confusion/error matrix reveals class-specific errors; overall accuracy alone can hide rare-class failure.

## Recommended workflow
1. **Define the geographic classification problem first.** Establish the actual land-cover, land-use, soil, ecological or other phenomenon, class definitions and source observation design; decide whether the task requires mapped states, class probabilities, transition evidence or aggregate class areas. Then choose spatial scale, minimum mapping unit, study extent, dates, acceptable errors and the grid needed to represent those phenomena. State unresolved ambiguity rather than silently encoding it.
2. **Inspect inputs.** For every source record CRS, transform, bounds, resolution, dimensions, dtype, band count, NoData/mask, valid-value range, and provenance. Check vector geometries and class attributes; check raster class codes against the legend. Reproject vector geometry to the target CRS before rasterizing.
3. **Choose and freeze a target grid from geographic support.** Select spatial resolution and extent from the source's actual observed feature scale, positional accuracy and purpose; a finer grid cannot create unmeasured habitat or land-cover detail. Prefer an authoritative reference raster when its support is appropriate, or define a justified projected CRS, pixel size, snapped origin and extent. For area/distance work use an appropriate projected/equal-area CRS, not degrees. All predictors and labels must align exactly before pixel-wise analysis. Use explicit reprojection rather than assuming equal dimensions imply alignment.
4. **Prepare labels and predictors.** Validate class schema; resolve unknown categories, overlaps, invalid geometries, cloud/quality masks, and missing values explicitly. Exclude masked/NoData pixels from training. Scale/normalize predictors only where the model requires it; do not scale categorical predictor bands as if continuous. Prevent temporal or spatial leakage between training and validation.
5. **Create the map.** For vector-to-raster, use `rasterio.features.rasterize` with target `out_shape` and affine transform. Decide `all_touched`; document overlap order / priority. For supervised mapping, split samples before tuning; spatially block/group splits when nearby samples are autocorrelated or deployment is to new areas. Fit preprocessing only on training data. Apply the trained model to valid pixels in manageable windows for large rasters. Keep class predictions as integer codes and optionally export per-class probabilities separately.
6. **Post-process only with a stated purpose.** A sieve/majority filter can remove isolated patches but alters map content, class area, and sometimes valid narrow features. Choose threshold in meaningful area units (convert to pixels using cell area), connectivity (4/8), and mask behavior; preserve an unfiltered copy and report changes. Do not smooth just to make a map look attractive.
7. **Write a geospatial output.** Preserve CRS, transform, dimensions, mask, legend/class metadata, and suitable integer dtype; use a NoData code outside the class-code domain or an explicit internal mask. Apply lossless compression and tiling for large GeoTIFFs. Add a color table or separate legend when useful. Record method, inputs, date, target grid, class schema, and processing parameters.
8. **Assess and report.** Use independent reference observations sampled with a design suitable to the objective (often stratified random sampling for class-specific estimates). Compare map and reference at the same support and spatial unit. Report sample design, confusion matrix, per-class producer's and user's accuracy, overall accuracy with uncertainty where possible, class counts/areas, and limitations. If samples are stratified or oversampled, use design weights for population-level accuracy/area estimates; raw sample proportions are not representative without appropriate weighting.

## Python implementation patterns

### Inspect and align
```python
import rasterio
with rasterio.open(path) as src:
    print(src.crs, src.transform, src.width, src.height,
          src.dtypes, src.nodata, src.bounds)
    labels = src.read(1, masked=True)  # masked array keeps invalid pixels distinct
    valid = ~labels.mask
```
Use `rasterio.warp.reproject` (and `calculate_default_transform` or an explicitly specified reference grid) for reprojection. For labels use `Resampling.nearest`; set destination dimensions, transform, CRS, and NoData deliberately. For multiple aligned arrays, assert identical CRS, transform, width, and height—not just equal shapes.

### Rasterize vectors
```python
from rasterio.features import rasterize

# gdf must already be transformed into target_crs and have valid geometries.
shapes = ((geom, int(code)) for geom, code in zip(gdf.geometry, gdf["class_code"])
          if geom is not None and not geom.is_empty)
labels = rasterize(
    shapes,
    out_shape=(height, width),
    transform=target_transform,
    fill=nodata_code,
    dtype="uint16",
    all_touched=False,
)
```
Confirm that `nodata_code` is not a real class. Rasterio's default replacement behavior means later overlapping shapes may overwrite earlier values; sort/preprocess features or implement a clear priority rule. Compare expected and actual feature coverage, especially for narrow polygons and boundaries.

### Reclassify safely
```python
import numpy as np
src = labels.astype(np.uint16)
out = np.full(src.shape, nodata_code, dtype=np.uint16)
for old_code, new_code in mapping.items():
    out[valid & (src == old_code)] = new_code
```
Check unmapped valid codes before accepting the output. Avoid arithmetic on labels (e.g., averaging class IDs); use explicit lookup tables. If merging categories, document the crosswalk and keep unknown codes masked or raise an error.

### Train and evaluate classifiers
Use scikit-learn pipelines, explicit class order (`labels=` in confusion matrix), and a spatial/group-aware holdout when needed. Validate preprocessing and hyperparameter tuning without using final test labels. `confusion_matrix(y_true, y_pred, labels=class_codes)` has reference/true classes on rows and mapped/predicted classes on columns in scikit-learn. Then:
- producer's accuracy / recall for class *i* = diagonal / row total (omission error = 1 − producer's accuracy);
- user's accuracy / precision for class *i* = diagonal / column total (commission error = 1 − user's accuracy);
- overall accuracy = diagonal sum / total for an unweighted simple sample.
For stratified or otherwise unequal-probability samples, construct a weighted error matrix consistent with the sampling design before population-level estimates. Do not report an unweighted overall accuracy as population accuracy when class sampling fractions differ.

## Assumptions and limits
- Class definitions are mutually exclusive at the cell support, exhaustive for valid mapped area, and temporally appropriate. If classes overlap conceptually, define a hierarchy or use multiple bands rather than inventing arbitrary precedence.
- Reference labels are sufficiently accurate and collected independently; imperfect or temporally mismatched reference data cap meaningful accuracy.
- Resolution and grid support are appropriate to the phenomenon. Rasterization and resampling create scale effects; boundary cells can be ambiguous.
- A model's validation estimates only the target population represented by the sample and split design. Random pixel splits can overstate performance where spatial autocorrelation or duplicate/near-duplicate observations exist.
- Class area from cell counts assumes known cell area. In a geographic CRS, cell area varies with latitude; use an equal-area/projected grid or calculate geodesic cell areas. Accuracy-adjusted area estimation is distinct from simply counting mapped cells.

## Common errors and remedies
- **Wrong CRS or grid shift:** outputs appear offset or cell-wise comparisons are invalid. Reproject and align to a common reference grid; inspect bounds and transforms.
- **Interpolated class IDs:** new fractional or nonsensical categories arise. Re-run with nearest or a justified mode aggregation; validate output codes against the allowed code set.
- **NoData treated as a class / code collision:** class totals and boundaries are corrupted. Use masked reads and a distinct sentinel/internal mask; check all valid values.
- **Rasterize all-touched surprises or overlap overwrite:** small features vanish, expand, or take unexpected values. Make inclusion and feature priority explicit and test on a small known area.
- **Unresolved category remapping:** old or unexpected codes persist. Assert source codes are subset of schema and output codes subset of target schema.
- **Random train/test pixel split leakage:** implausibly high score but poor geographic transfer. Hold out spatial blocks, regions, or dates consistent with deployment.
- **Training data reused as validation:** optimistic accuracy. Use an independent probability sample or a genuinely held-out design.
- **Only overall accuracy reported:** rare classes may be nearly unusable. Report class-level metrics, sample counts, uncertainty, and design.
- **Sieve removes meaningful small features:** filtering changes class distribution or deletes narrow corridors. Convert threshold to physical units, inspect before/after, preserve raw output, and quantify changed area.
- **Wrong dtype / NoData truncation:** codes overflow or NoData aliases a class. Choose dtype by code range and test round-trip values.

### Geographic validity and diagnosis

Inspect sample polygons/cells in transition zones, mixed landscapes, source coverage edges and any physically meaningful boundaries against source imagery, survey plots or other credible references where available. A cluster of misclassified pixels may reflect systematic sampling bias, geographic transfer to a new ecosystem, seasonal changes, class ontology mismatch or grid registration—not just a classifier bug. Report confusion by class *and geographic strata*, and compare spatial holdouts with ordinary random splits if spatial dependence matters. For an unexpected class-area change, inspect legend crosswalk, no-data footprint, minimum mapping unit and temporal support before interpreting it as environmental change. Retain uncertainty or ambiguity when evidence cannot distinguish competing classes.

## Verification and expected outcomes
Before delivery, run automated checks:
1. Output opens successfully; CRS, transform, dimensions, dtype, NoData/mask, and bounds match the target grid.
2. All valid output values belong to the declared class set; all source codes are mapped or explicitly excluded; no unexpected fractional values exist.
3. Valid-cell count and NoData footprint are plausible and compared with inputs; no unintended mask expansion/loss occurred.
4. Pixel counts sum to valid-cell count. Class area calculations use correct units and cell area; totals reconcile with mapped valid extent within expected boundary/grid effects.
5. For a pure reclassification, verify cell-by-cell that each valid input code maps exactly to the intended output code and that valid/NoData status is unchanged.
6. For reprojection/rasterization, inspect a rendered overlay and sample known locations/boundaries; confirm expected labels and orientation (north-up transform, row/column convention).
7. For classification, inspect spatially distributed holdout predictions, class confusion/metrics, sample counts, and spatial residual/error patterns; compare against a simple baseline. Check probability rasters sum to approximately one over valid cells if probabilities are intended.
8. For post-processing, quantify changed pixels and area by class, verify only allowed classes remain, and inspect cases around small/narrow features.
9. Save reproducible metadata: code/version, source IDs, parameters, random seeds, target-grid specification, class legend, and validation design.

Expected deliverables are a georeferenced integer class raster with explicit mask/NoData, a class legend and provenance, concise summary statistics, and a validation report whose accuracy claims match the sampling design. A visually plausible map alone is not evidence of correctness.

## Source basis and references
- Rasterio documentation: [resampling](https://rasterio.readthedocs.io/en/stable/topics/resampling.html), [reprojection](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [NoData masks](https://rasterio.readthedocs.io/en/stable/topics/masks.html), and [`features.rasterize`](https://rasterio.readthedocs.io/en/stable/api/rasterio.features.html).
- GDAL documentation: [raster sieve](https://gdal.org/en/stable/programs/gdal_raster_sieve.html) (removes connected regions below a pixel threshold and assigns the largest neighbor's value; threshold and connectivity matter).
- Olofsson, P. et al. (2014), “Good practices for estimating area and assessing accuracy of land change,” *Remote Sensing of Environment* 148, 42–57. [doi:10.1016/j.rse.2014.02.015](https://doi.org/10.1016/j.rse.2014.02.015). Emphasizes reference data, probability sampling, design-consistent accuracy/area estimates, and uncertainty.
- Höhle, J. (2015), “Assessment of the thematic accuracy of land cover maps,” *ISPRS Annals* II-3/W5, 187–193. [doi:10.5194/isprsannals-II-3-W5-187-2015](https://doi.org/10.5194/isprsannals-II-3-W5-187-2015). Discusses error matrices, class-specific accuracy, stratified sample weighting, and risks of correlated checkpoints.
