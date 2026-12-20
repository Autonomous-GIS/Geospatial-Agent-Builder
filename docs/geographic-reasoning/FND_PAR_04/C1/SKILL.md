# Python GIS Skill: Road–Land-Cover Relationships

## Purpose

Use this skill to design, implement, and verify reproducible GIS analyses of how roads relate spatially to land cover. Typical questions include:

- What land-cover types occur near roads?
- How does land-cover composition change with distance from roads?
- How much road length crosses or borders each land-cover type?
- Do road classes differ in the land cover around them?
- Are observed patterns stronger than expected given the landscape’s overall land-cover composition?

This skill covers vector and raster data workflows using Python. It emphasizes correct coordinate systems, explicit measurement choices, uncertainty, and validation.

## Working principles

1. **Define the relationship before choosing a method.** “Near,” “crosses,” “adjacent to,” and “associated with” are different spatial questions.
2. **Use an appropriate projected CRS for measurements.** Do not calculate buffers, lengths, or areas directly in longitude/latitude.
3. **Keep the analysis unit explicit.** A road segment, road class, buffer, raster cell, and study area are not interchangeable units.
4. **Handle overlaps deliberately.** Buffers around separate roads may overlap; decide whether overlapping areas count once or once per road.
5. **Do not interpret spatial association as causation.** Road placement, terrain, settlement, land ownership, and other factors may explain observed patterns.
6. **Preserve and report data limitations.** Map scale, raster resolution, classification accuracy, road positional accuracy, and date mismatch affect results.
7. **Verify geometry and calculations independently.** Check CRS, valid geometry, units, totals, and sample locations before interpreting outputs.

## Select a method

| Question | Suitable method | Main output |
|---|---|---|
| What cover types are near roads? | Road buffers or distance bands; land-cover overlay or zonal statistics | Area and proportion by class and distance |
| What cover types do roads pass through? | Intersect roads with land-cover polygons, or sample raster cells along roads | Length by land-cover class |
| What cover types border roads? | Road-edge or corridor analysis | Boundary length or adjacent class |
| How does cover vary with distance? | Concentric distance bands around roads | Composition by distance band |
| Are road classes associated with different cover? | Stratified summaries and statistical models | Class-specific estimates and uncertainty |
| Is road proximity related to a cover outcome? | Regression, with spatial dependence and confounding considered | Conditional association, not necessarily causal effect |
| Does the road network fragment habitat? | Patch, barrier, connectivity, or effective mesh-size metrics | Fragmentation measures, with explicit ecological assumptions |

## Key concepts and assumptions

### Distance and buffers

A buffer is a geometric region around a feature. A buffer of radius \(r\) answers a “within \(r\)” question, not necessarily an ecological impact question. Buffer width should be justified by the process being studied, the road type, and the resolution of the data. Consider multiple distance bands rather than selecting one threshold without sensitivity testing.

### Road representation

Road centerlines have length but no width. A centerline buffer can approximate a road corridor, but its area includes land on both sides of the road and does not automatically represent the physical road footprint. If the physical footprint matters, use road polygons or a documented width model.

### Land-cover composition

For class \(c\) in zone \(z\):

\[
p_{z,c} = \frac{A_{z,c}}{A_z}
\]

where \(A_{z,c}\) is the area of class \(c\) in the zone and \(A_z\) is the valid, classified area of the zone. Exclude NoData from the denominator unless the analysis explicitly treats it as a class.

### Length by cover type

For road length intersecting class \(c\):

\[
L_c = \sum_i \operatorname{length}(\text{road}_i \cap \text{class}_c)
\]

This describes where roads occur, not the area of land-cover class affected by roads. For raster land cover, the result depends on the sampling or cell-intersection method and raster resolution.

### Spatial association and causation

A higher share of a land-cover class near roads may reflect where roads were built rather than a road-caused change. Avoid causal language unless the study design supports causal inference, such as a defensible before–after/control design with suitable controls.

## Recommended workflow

### 1. Define the analysis

Record:

- Study area and analysis date.
- Road types and whether service roads, private roads, or trails are included.
- Land-cover source, classification date, resolution or mapping scale, and class definitions.
- Distance bands or buffer widths, with rationale.
- Measurement units and target CRS.
- Treatment of overlapping buffers, road duplicates, bridges, tunnels, and NoData.
- Analysis unit and intended interpretation.

Create a small test area and verify the workflow before processing the full dataset.

### 2. Inspect and prepare data

Use GeoPandas and Shapely for vector data and Rasterio for raster data.

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg")
study_area = gpd.read_file("study_area.gpkg")
landcover = gpd.read_file("landcover.gpkg")  # if polygon land cover

print(roads.crs, study_area.crs, landcover.crs)
print(roads.geom_type.value_counts())
print(roads.is_valid.sum(), len(roads))
```

Check for:

- Missing or incorrect CRS metadata.
- Invalid, empty, or null geometries.
- Duplicate or overlapping road segments.
- Mixed geometry types.
- Unintended gaps, slivers, or overlaps in polygon land cover.
- Raster NoData, scale, transform, pixel size, and class codes.
- Date and geographic coverage consistency across datasets.

Do not assign a CRS merely to make layers appear aligned. Use `set_crs()` only when the coordinates’ CRS is known but missing; use `to_crs()` to transform coordinates.

### 3. Choose a measurement CRS

Use a projected CRS appropriate to the study area:

- For local distances and lengths, choose a suitable local projected CRS.
- For area comparisons over larger regions, use an equal-area projection.
- If one CRS is not appropriate for all measurements, calculate distance/length and area in separate suitable CRSs.

```python
target_crs = "EPSG:32610"  # Example only: replace with a suitable local CRS.

roads_m = roads.to_crs(target_crs)
study_m = study_area.to_crs(target_crs)
```

Never assume a particular EPSG code is suitable for the study location. Document the CRS and units. Confirm that projected coordinates are in the expected units, usually metres.

### 4. Restrict analysis to the study area

Clip or filter to the study area when appropriate, while retaining enough surrounding context for the largest buffer. Clipping roads exactly to the boundary can truncate buffer influence near the edge. For edge-sensitive analyses, either use a larger processing extent or flag boundary-affected zones.

```python
study_union = study_m.geometry.union_all()
roads_in_area = gpd.clip(roads_m, study_m)
```

For older GeoPandas versions, `unary_union` may be available where `union_all()` is not.

## Common analysis patterns

### A. Land cover within road buffers or distance bands

#### Vector land-cover polygons

Use overlays or spatial intersections to calculate area by class. First decide whether buffer zones are:

- **Per-road zones:** overlapping buffer areas are counted for each road separately. Useful for road-level exposure, but totals are not unique landscape area.
- **Unique network zones:** buffers are dissolved, so each location is counted once. Useful for total area near the road network.
- **Grouped zones:** buffers are dissolved by road class or another grouping. Overlap between groups still requires a stated allocation rule.

Example: unique land-cover area within a network buffer.

```python
import geopandas as gpd

width_m = 100

buffers = roads_in_area[["geometry"]].copy()
buffers["geometry"] = buffers.geometry.buffer(width_m)
network_zone = gpd.GeoDataFrame(
    geometry=[buffers.geometry.union_all()],
    crs=roads_in_area.crs
)

# Repair or inspect invalid input geometry before relying on overlay results.
lc_m = landcover.to_crs(roads_in_area.crs)

pieces = gpd.overlay(
    lc_m[["class", "geometry"]],
    network_zone,
    how="intersection",
    keep_geom_type=True
)
pieces["area_m2"] = pieces.geometry.area

area_by_class = pieces.groupby("class")["area_m2"].sum()
valid_area = area_by_class.sum()
proportion_by_class = area_by_class / valid_area
```

For multiple distance bands, create non-overlapping annuli. For example, the 100–300 m band is the 300 m buffer minus the 100 m buffer. Do not sum nested buffers as if they were independent zones.

#### Raster land cover

Use categorical-aware zonal statistics. Avoid bilinear or cubic resampling of class codes; use nearest-neighbor resampling for categorical rasters. Ensure the zone geometry and raster are in the same CRS.

For repeated zonal analyses, consider `exactextract` for fractional pixel coverage. A simple masked-array approach is useful for small or moderate workloads but can be slow for many zones.

```python
import numpy as np
import rasterio
from rasterio.mask import mask

# zone_geom must be in the raster CRS and be a GeoJSON-like geometry.
with rasterio.open("landcover.tif") as src:
    zone_raster_crs = src.crs
    nodata = src.nodata

    # Reproject the zone to src.crs before this step if needed.
    arr, out_transform = mask(
        src,
        [zone_geom],
        crop=True,
        filled=False
    )

    values = arr[0]
    valid = ~np.ma.getmaskarray(values)
    if nodata is not None:
        valid &= values != nodata

    classes, counts = np.unique(values[valid], return_counts=True)
    pixel_counts = dict(zip(classes.tolist(), counts.tolist()))
```

Pixel counts become area only when pixel area is appropriate and constant. In a projected raster with square pixels, pixel area is approximately `abs(src.transform.a * src.transform.e)` in map units squared. For geographic rasters, pixel ground area varies with latitude; reproject to an appropriate equal-area grid or calculate area geodesically. Partial pixel coverage can bias results, especially for narrow buffers; use fractional coverage where accuracy requires it.

### B. Road length by land-cover class

#### Vector land-cover polygons

Intersect roads and polygons, then calculate segment lengths in a projected CRS. Clean geometries and handle overlaps in land-cover polygons first: overlapping classes can cause road length to be counted more than once.

```python
roads_for_intersection = roads_in_area[["road_id", "road_class", "geometry"]]
lc_for_intersection = lc_m[["class", "geometry"]]

segments = gpd.overlay(
    roads_for_intersection,
    lc_for_intersection,
    how="intersection",
    keep_geom_type=True
)

segments["length_m"] = segments.geometry.length
length_by_class = segments.groupby("class")["length_m"].sum()
```

If the road layer contains duplicate centerlines or overlapping road categories, remove or reconcile them before interpreting totals. Decide how to treat bridges and tunnels: a two-dimensional intersection may assign them to land cover beneath the structure even when they do not interact with it on the ground.

#### Raster land-cover data

Options include:

- Sample the raster at regular points along each road.
- Rasterize roads and count intersected cells by class.
- Use an exact line–cell intersection method to allocate road length to crossed pixels.

Point sampling is straightforward but can miss narrow classes and is sensitive to sample spacing. Choose spacing relative to raster resolution, document it, and test sensitivity. Nearest-neighbor extraction is appropriate for categorical classes.

### C. Adjacent land cover

“Adjacent” may mean a class touches a road footprint, lies within a specified distance, or shares a boundary with a road polygon. These definitions produce different results. Centerlines alone do not define a road edge. If using a centerline buffer as a proxy, report its width and interpret the result as corridor exposure, not literal edge adjacency.

For polygon adjacency, distinguish shared boundaries from mere proximity. Use a spatial index or spatial join to identify candidates, then calculate shared-boundary length when that is the intended metric.

### D. Compare road classes or distance bands

Summarize both absolute values and normalized measures:

- Area or length by land-cover class.
- Proportion of valid area by class.
- Road length per unit area, where relevant.
- Differences from study-area background composition.

Use comparable denominators. A large buffer naturally contains more land than a small one; compare proportions or standardized rates when the question concerns composition rather than total amount. Report sample sizes and uncertainty, not only percentages.

### E. Statistical analysis

Start with descriptive summaries and plots. For inferential analysis:

- Use a model appropriate to the response: binomial or multinomial for class composition, Poisson or negative binomial for counts/length-related counts, and suitable continuous-response models for proportions or area.
- Consider road class, terrain, settlement, land ownership, protection status, and other plausible confounders.
- Account for spatial dependence, repeated observations along the same road, and clustering by region or road.
- Avoid treating every raster cell or closely spaced road sample as an independent observation.
- Check model assumptions, residual spatial autocorrelation, influential observations, and sensitivity to buffer width and data resolution.

If comparing observed road proximity to a landscape baseline, construct a defensible reference or null model. A simple random background sample may be biased if road placement is constrained by terrain, water, land use, or accessibility.

## Implementation guidance

### Geometry and overlay hygiene

- Work on copies when modifying geometries.
- Use a spatial index for large datasets; GeoPandas overlays and spatial joins generally use one internally, but confirm performance.
- Repair invalid geometries only with a documented method and inspect the result. Geometry repair can alter boundaries.
- Remove or explain zero-length geometries and empty intersections.
- Preserve stable feature IDs through clipping and overlay.
- Use consistent, explicit field names and units.
- Save intermediate outputs with metadata when processing is long-running.

### Buffer overlap policy

Decide before calculating totals:

- **Dissolve all buffers:** unique land area near any road.
- **Keep buffers separate:** road-level exposure; overlaps contribute repeatedly.
- **Dissolve by road class:** unique area near each class, but cross-class overlap can still be counted in multiple classes.
- **Allocate overlaps:** assign cells or areas to the nearest road, road class, or another explicit rule.

Do not compare totals across policies as if they measure the same quantity.

### Edge effects

Buffers near the study boundary may extend outside the mapped land-cover extent or study area. Options include:

- Process an expanded study extent, then report only the target area.
- Clip buffers to the study boundary and state that the measurement is boundary-truncated.
- Exclude boundary-affected features using a documented rule.

### Raster alignment and resolution

- Check that the raster transform, CRS, pixel size, and extent are as expected.
- Do not compare rasters with differing grids without an explicit alignment procedure.
- Reproject categorical land cover with nearest-neighbor resampling.
- Consider whether the raster cell size is too coarse for the buffer width or road corridor.
- If a road is narrower than one pixel, raster-based crossing estimates may be unstable.

## Assumptions to state

A reproducible analysis should explicitly state relevant assumptions, including:

- The road dataset represents the roads of interest and has adequate positional accuracy.
- The land-cover map is suitable for the study date and classification purpose.
- The selected CRS yields acceptable length and area measurements.
- The buffer width or distance band is meaningful for the question.
- Any treatment of overlapping buffers, overlapping classes, NoData, and boundary effects is specified.
- Two-dimensional geometry is adequate, or bridges/tunnels are handled separately.
- Raster cells are treated as categorical observations, with any partial-cell approximation documented.
- Statistical independence is not assumed where observations are spatially clustered unless justified.

## Common errors and how to prevent them

| Error | Consequence | Prevention |
|---|---|---|
| Buffering in longitude/latitude | Distances vary and are in degrees | Reproject to a suitable projected CRS first |
| Using `set_crs()` instead of `to_crs()` | Coordinates are mislabeled, not transformed | Assign only known missing CRS; transform with `to_crs()` |
| Counting nested buffers as separate bands | Double-counted area | Build mutually exclusive annuli |
| Summing overlapping road buffers | Inflated unique-area totals | Dissolve or define an overlap-allocation rule |
| Treating NoData as a land-cover class | Biased composition | Exclude NoData from the valid-area denominator |
| Bilinear resampling of class codes | Invented class values | Use nearest neighbor for categorical rasters |
| Measuring area in a non-equal-area CRS across a large region | Distorted area comparisons | Use an appropriate equal-area CRS or geodesic methods |
| Ignoring polygon overlaps or gaps | Double-counted or missing area/length | Validate the land-cover coverage and resolve topology |
| Intersecting bridge centerlines with underlying land cover | Misclassified road exposure | Use elevation/structure attributes or exclude affected segments |
| Interpreting correlation as road impact | Unsupported causal conclusion | State limits; use a causal design if impact is the target |
| Comparing raw totals across differently sized zones | Misleading comparisons | Normalize by area, length, or another relevant denominator |
| Using a buffer width smaller than the data’s positional accuracy | False precision | Match scale and tolerance to data quality |

## Expected outputs

A well-documented workflow should produce:

1. A cleaned, consistently projected analysis dataset.
2. A table of land-cover area and proportion by road buffer, distance band, road class, or region.
3. A table of road length by land-cover class when crossing is analyzed.
4. Clear records of buffer definitions, overlap policy, NoData handling, units, CRS, and source dates.
5. Maps showing roads, analysis zones, and land-cover classes.
6. Optional statistical results with sample sizes, uncertainty, assumptions, and model diagnostics.
7. Reproducible code and a validation summary.

## Verification and quality assurance

### Before analysis

- Confirm every layer has the expected CRS and overlaps spatially after transformation.
- Inspect several features visually against a basemap or authoritative reference.
- Check geometry validity, empties, duplicates, and unexpected road classes.
- Confirm land-cover class values, legends, NoData code, and raster resolution.
- Run a hand-check on a small test area.

### During analysis

- Assert expected geometry types and coordinate systems.
- Verify that buffer widths and measurements use the intended units.
- Check that intersection results have non-negative lengths and areas.
- Compare counts before and after clipping, dissolving, and overlay.
- Log excluded features and failed operations.

### After analysis

- For a unique-area analysis, verify class areas sum to the valid classified area of the zone within tolerance.
- For land-cover polygons, compare the total mapped area before and after overlay and investigate gaps or overlaps.
- Confirm that road-length totals by class are plausible relative to total road length. Differences may be expected for uncovered areas, overlaps, or excluded structures, but should be explained.
- Check that proportions sum to approximately 1 for each zone when all valid classes are included.
- Inspect sample intersections and buffer boundaries on a map.
- Recalculate a few features manually or with an independent method.
- Test sensitivity to buffer width, raster resolution, sampling spacing, and CRS where relevant.
- Preserve a processing log, software versions, and parameters.

Example consistency check:

```python
import numpy as np

# For a single-zone polygon overlay, compare class-area sum with
# the valid land-cover area inside the zone.
assert np.all(area_by_class >= 0)

if valid_area > 0:
    proportions = area_by_class / valid_area
    assert np.isclose(proportions.sum(), 1.0, atol=1e-6)
```

The tolerance should reflect geometry precision, raster discretization, and the method used. A failed check is a prompt to investigate—not a reason to silently renormalize results.

## Reporting guidance

Report findings in terms that match the method:

- Say “land-cover composition within 100 m of mapped road centerlines,” not “road-affected land,” unless impact was measured.
- Distinguish area near roads from road length through land cover.
- State whether overlapping corridors were dissolved.
- Include the CRS, buffer distances, land-cover source and date, road source and date, and NoData policy.
- Describe important uncertainty and sensitivity results.
- Avoid implying that differences are caused by roads unless the study design supports that claim.