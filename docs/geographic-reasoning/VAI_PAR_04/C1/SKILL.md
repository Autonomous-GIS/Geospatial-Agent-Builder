# Developed-Land Measurements with Python GIS

## Purpose

Use this skill to measure **developed land** from vector or raster GIS data in Python. It covers area, percentage of an area of interest (AOI), development intensity, and change over time. The central requirement is to define *developed* operationally before calculating it: different datasets and classification schemes measure different things.

## When to use this skill

Apply these methods when asked to:

- Calculate developed area or the share of an AOI that is developed.
- Summarize development by parcel, municipality, watershed, grid, or other reporting unit.
- Measure impervious cover, built-up cover, or land-cover classes associated with development.
- Compare developed land across dates or scenarios.
- Explain or validate a developed-land measurement.

Do not treat “developed land,” “urban land,” “built-up land,” “building area,” and “impervious surface” as interchangeable.

---

## Core concepts

### Define the metric

Record the metric’s definition before processing. Examples include:

- **Developed land-cover area:** area assigned to a specified set of developed land-cover classes.
- **Impervious area:** area covered by a surface that prevents or substantially limits infiltration, such as roofs and pavement.
- **Building footprint area:** the unioned area of building polygons.
- **Developed parcel area:** area of parcels meeting a specified development criterion. This may count whole parcels, not only the developed portions.
- **Developed share:** developed area divided by a stated denominator, usually AOI land area or total AOI area.

State whether the denominator includes water, wetlands, roads, or other excluded areas. A “percent developed” value is not reproducible without this choice.

### Distinguish area from intensity

A dataset may represent land-cover categories, percent imperviousness, building footprints, or zoning/land use. These measure different properties:

- Land-cover classes describe mapped surface or cover types.
- Imperviousness estimates the fraction of a pixel or location that is impervious.
- Building footprints represent structures, not all developed surfaces.
- Zoning describes allowed or intended use, not necessarily current development.

Choose the source that matches the question, and label the resulting metric accordingly.

### Area and coordinate systems

Area calculations require appropriate measurement units and a suitable coordinate reference system (CRS).

- Do **not** calculate area from longitude/latitude coordinates using ordinary planar geometry operations.
- For local or regional work, use a suitable projected CRS. Use an equal-area CRS when area preservation is important, especially for large regions.
- A local UTM CRS can be suitable for compact areas but may be unsuitable for multi-zone or very large areas.
- For global or geodesic area calculations, use an explicitly geodesic method rather than treating degrees as linear units.
- Record the CRS and area units in outputs.

GeoPandas and Shapely `.area` return square units of the geometry’s CRS. Convert those units deliberately.

### Overlap and double counting

Summing overlapping developed polygons can overstate area. For land area, union or dissolve overlapping features before calculating area. This matters for overlapping building, road, land-cover, or parcel layers.

A count of whole developed parcels is different from the area of developed portions of those parcels. Make that distinction explicit.

---

## Method selection

| Available data | Recommended method | Best suited to | Main limitation |
|---|---|---|---|
| Non-overlapping land-cover polygons | Select configured developed classes, dissolve, intersect with AOIs, measure area | Class-based developed-land area | Result depends on class definitions and mapping scale |
| Imperviousness raster | Sum pixel impervious fractions times pixel area | Impervious area or percent impervious | Resolution and fractional-value assumptions affect accuracy |
| Categorical land-cover raster | Count pixels in configured developed classes and multiply by pixel area | Raster class area summaries | Boundary pixels and raster resolution create approximation |
| Building footprints | Union footprints and measure area | Building coverage or footprint area | Does not include yards, roads, parking, or other developed cover |
| Parcels with development attributes | Apply an explicit development criterion; summarize parcel or intersected area | Parcel-level development statistics | Criterion and parcel geometry may not represent actual developed surface |
| Multiple overlapping developed-surface layers | Union the relevant surfaces before measuring | Combined mapped developed footprint | Input categories may overlap or use inconsistent definitions |

Use the least complicated method that matches the requested metric and source data. Do not silently substitute one method for another.

---

## Recommended workflow

1. **Clarify the requested metric.** Define developed classes or criteria, numerator, denominator, units, treatment of water, and whether the output is area, share, or both.
2. **Inspect the inputs.** Check CRS, geometry or raster metadata, class values, nodata, units, resolution, dates, and known coverage gaps.
3. **Choose the measurement CRS.** Use a suitable projected or equal-area CRS, or a geodesic method.
4. **Validate and prepare geometries.** Repair invalid geometries where appropriate, handle empty geometries, and avoid unintended duplicate AOIs.
5. **Normalize spatial overlap.** Dissolve or union developed features when the metric is surface area.
6. **Clip or mask to the AOI.** Define how boundary pixels or boundary features are handled.
7. **Calculate areas and denominators consistently.**
8. **Check results.** Run the verification checks below and investigate unexpected values.
9. **Document assumptions and provenance.** Include input data, dates, class rules, CRS, units, boundary treatment, and processing choices.

---

## Implementation guidance

### Inspect data before measuring

For vector inputs, inspect:

- `crs`, geometry types, feature count, null and empty geometries.
- Attribute fields and the values used to identify developed features.
- Whether features overlap or contain duplicates.

For raster inputs, inspect:

- CRS, transform, pixel dimensions, dimensions, nodata, band meanings, and data type.
- Whether values are categories, percentages, proportions, or scaled integers.
- Whether the raster is already aligned to the AOI or other rasters.
- The raster’s date and spatial resolution.

Do not assign a CRS just to make a calculation possible. `set_crs()` labels coordinates; it does not transform them. Use `to_crs()` to transform coordinates when the original CRS is known.

### Vector workflow: developed polygons and AOIs

This example computes developed area and percent developed for each AOI. It assumes `developed` contains the features to count as developed, `aoi` contains reporting areas, and both have correctly defined CRSs.

```python
import geopandas as gpd
import shapely
from pyproj import CRS

# Select a suitable projected/equal-area CRS for the study area.
# Replace this example with a CRS appropriate to the region.
area_crs = "EPSG:6933"

dev = developed.copy()
zones = aoi.copy()

dev = dev.loc[dev.geometry.notna() & ~dev.geometry.is_empty].copy()
zones = zones.loc[zones.geometry.notna() & ~zones.geometry.is_empty].copy()

# Repair invalid geometries if needed. Inspect changes in production workflows.
dev.geometry = dev.geometry.apply(
    lambda g: shapely.make_valid(g) if not g.is_valid else g
)
zones.geometry = zones.geometry.apply(
    lambda g: shapely.make_valid(g) if not g.is_valid else g
)

dev = dev.to_crs(area_crs)
zones = zones.to_crs(area_crs)

# Dissolve developed polygons to prevent overlap from being counted twice.
dev_union = dev.geometry.union_all()

# Intersect the developed union with each AOI.
zones["aoi_area_m2"] = zones.geometry.area
zones["developed_area_m2"] = zones.geometry.intersection(dev_union).area

zones["developed_pct"] = (
    100 * zones["developed_area_m2"] / zones["aoi_area_m2"]
)

# Optional conversions.
zones["aoi_area_ha"] = zones["aoi_area_m2"] / 10_000
zones["developed_area_ha"] = zones["developed_area_m2"] / 10_000
zones["developed_area_ac"] = zones["developed_area_m2"] / 4_046.8564224
```

If using a projected CRS whose linear units are not metres, convert areas using the CRS unit conversion factor. Do not label square CRS units as square metres without checking.

For a class-coded polygon layer, select classes explicitly before dissolving:

```python
developed_classes = {"developed_low", "developed_medium", "developed_high"}

dev = landcover.loc[landcover["class_name"].isin(developed_classes)].copy()
```

Use the actual class codes and definitions for the dataset. Keep the class rule in the output metadata or processing log.

#### Summarizing by reporting units

If reporting units overlap, calculate each independently only if overlapping results are intended. To create mutually exclusive totals, first resolve overlaps according to a documented rule. If features should be assigned to exactly one zone, use a defined assignment rule (for example, centroid assignment or largest-area intersection) rather than relying on incidental spatial-join behavior.

#### Parcel-based metrics

Choose one of these interpretations and name it clearly:

- **Count/share of parcels classified as developed:** apply a documented parcel-level criterion, then count parcels.
- **Area of entire developed parcels:** sum the full area of parcels meeting that criterion.
- **Area of mapped developed surfaces inside parcels:** intersect surface features with parcels and measure the intersection.

These outputs are not equivalent. For whole-parcel area, ensure parcels do not overlap or double-count land.

### Raster workflow: categorical land cover

For a categorical raster, count cells in a configured set of developed classes and multiply by cell area. The following pattern uses pixel-center inclusion by default and assumes a projected raster CRS with linear units.

```python
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from shapely.geometry import mapping
from pyproj import CRS

def categorical_area_by_aoi(
    raster_path,
    aoi_gdf,
    developed_values,
    *,
    all_touched=False,
):
    """Return developed area and valid AOI raster area, in square metres.

    all_touched=False includes pixels whose centers fall within an AOI.
    all_touched=True includes every pixel touched by an AOI boundary.
    """
    results = []

    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("Raster has no CRS.")

        raster_crs = CRS.from_user_input(src.crs)
        if not raster_crs.is_projected:
            raise ValueError(
                "Use a suitable projected raster/CRS or a geodesic area method."
            )

        # Conversion from one CRS linear unit to metres.
        unit_to_m = raster_crs.axis_info[0].unit_conversion_factor
        pixel_area_m2 = abs(
            src.transform.a * src.transform.e - src.transform.b * src.transform.d
        ) * unit_to_m**2

        zones = aoi_gdf.to_crs(src.crs)

        values = src.read(1)
        valid = src.read_masks(1) > 0

        for idx, geom in zones.geometry.items():
            if geom is None or geom.is_empty:
                results.append((idx, 0.0, 0.0))
                continue

            inside = geometry_mask(
                [mapping(geom)],
                out_shape=(src.height, src.width),
                transform=src.transform,
                invert=True,
                all_touched=all_touched,
            )

            measured = inside & valid
            developed = measured & np.isin(values, list(developed_values))

            developed_area_m2 = developed.sum() * pixel_area_m2
            valid_area_m2 = measured.sum() * pixel_area_m2
            results.append((idx, developed_area_m2, valid_area_m2))

    return results
```

This example reads the full raster into memory. For large rasters, process AOIs in windows or use a zonal-statistics workflow designed for large datasets. Check whether the source raster uses a scale factor or a separate validity mask; do not assume nodata is represented only by a particular numeric value.

The `all_touched` setting changes boundary treatment. Neither setting is universally correct:

- `False` uses pixel-center inclusion and is a common choice for categorical summaries.
- `True` includes all touched pixels and often increases measured area, especially for small or narrow AOIs.

Choose and report one consistently.

### Raster workflow: fractional imperviousness

If each valid pixel contains an impervious fraction \(f_i\) from 0 to 1, calculate:

\[
\text{impervious area} = \sum_i f_i \times \text{pixel area}_i
\]

If values are percentages from 0 to 100, divide by 100 first. If values are scaled integers, apply the documented scale factor. Do not count every nonzero fractional pixel as fully impervious unless the requested metric explicitly defines it that way.

### Boundary and resolution considerations

Raster area is an estimate determined by pixel size, alignment, and inclusion rule. For greater spatial precision:

- Use a finer-resolution source if appropriate and available.
- Use fractional pixel coverage for AOI-boundary pixels when supported and justified.
- For comparisons, use consistent grids, alignment, resolution, class rules, and boundary treatment.
- Avoid resampling categorical data with bilinear or cubic interpolation; use nearest-neighbor or an explicitly justified aggregation method.

Vector boundaries may also have positional uncertainty. Additional decimal places do not make a result more accurate than its source data.

---

## Assumptions to state

A defensible result should document the assumptions that apply, including:

- The operational definition of developed land and the selected classes or feature criteria.
- Whether the result represents land cover, imperviousness, buildings, zoning, parcels, or another concept.
- The AOI denominator, including treatment of water and excluded areas.
- The area CRS, units, and any conversions.
- Whether overlapping features were dissolved, counted once, or retained.
- The raster pixel-inclusion rule and treatment of nodata.
- The source dates, resolutions, classification scheme, and relevant known limitations.
- Any geometry repair, filtering, clipping, or resampling performed.

If the input does not support the requested concept, explain the mismatch and offer an appropriate alternative rather than reporting a misleading metric.

---

## Common errors and how to avoid them

| Error | Consequence | Prevention |
|---|---|---|
| Measuring area in a geographic CRS | Invalid or misleading planar area | Reproject to a suitable projected/equal-area CRS or use geodesic area |
| Misusing `set_crs()` instead of `to_crs()` | Coordinates are mislabeled, not transformed | Confirm the source CRS; transform with `to_crs()` |
| Summing overlapping polygons | Double-counted developed area | Union/dissolve surfaces before area calculation |
| Calling building footprint area “developed land” | Omits roads, parking, and other developed surfaces | Name the metric accurately or use broader cover data |
| Using whole developed parcel areas as developed-surface area | Overstates the mapped developed portion | Report parcel area separately from surface area |
| Treating all raster values as valid | Nodata is included in the numerator or denominator | Use the raster validity mask and verify class values |
| Treating any nonzero impervious value as 100% impervious | Overestimates impervious area | Apply documented fractions and scale factors |
| Mixing raster grids or dates in change analysis | Apparent change may reflect grid or source differences | Harmonize grids, class definitions, dates, and coverage |
| Resampling categorical data bilinearly | Creates invalid class values | Use nearest-neighbor or a suitable categorical aggregation |
| Omitting the denominator definition | Percent developed cannot be interpreted or reproduced | State exactly which AOI area is used |
| Repairing geometry without inspection | May alter topology or create unexpected components | Log repairs, inspect failures, and compare before/after counts and areas |
| Reporting excessive precision | Implies unsupported accuracy | Round in line with source resolution and positional accuracy |

---

## Expected outcomes

A typical area-summary output should include, at minimum:

- AOI identifier.
- Developed area, with units.
- AOI denominator area, with units.
- Developed percentage, if requested.
- Metric definition or class rule.
- Data date or period.
- Area CRS and raster boundary rule, where applicable.

For example:

| AOI | Developed area (ha) | AOI land area (ha) | Developed (%) |
|---|---:|---:|---:|
| Zone A | 125.4 | 810.2 | 15.5 |

Keep calculation precision internally; round only for presentation. Do not present a percentage without its denominator definition.

For a change analysis, report the dates and method consistently. A difference in mapped developed area is not necessarily a measure of new construction: it can also reflect classification changes, source updates, resolution differences, or boundary changes.

---

## Verification and quality control

Perform checks before accepting results:

1. **CRS check:** Confirm all inputs were transformed, not merely relabeled, and the area CRS is appropriate for the study region.
2. **Bounds check:** Ensure AOIs overlap the intended data coverage. Reprojected bounds should be plausible.
3. **Geometry check:** Record invalid, empty, and repaired geometries. Investigate unexpected changes in feature counts or areas.
4. **Range check:** Developed area should be nonnegative. For a non-overlapping AOI denominator, developed area should not exceed that denominator beyond small numerical tolerance. Percentages should normally be between 0 and 100.
5. **Overlap check:** Confirm that overlapping developed features cannot inflate the unioned surface area.
6. **Raster check:** Inspect unique values, nodata, masks, scale factors, pixel size, and CRS. Confirm that selected classes actually occur in the AOI.
7. **Visual check:** Map the AOI, developed inputs, and measured intersections or raster mask. Inspect edges, holes, gaps, and apparent misalignment.
8. **Independent spot check:** Manually verify a small AOI or one reporting unit using a second calculation or a GIS viewer.
9. **Area balance check:** Compare summed reporting-unit results with an independently calculated study-area total when zones are expected to be mutually exclusive and exhaustive.
10. **Sensitivity check:** Where boundary treatment, class selection, or resolution could materially affect results, recalculate plausible alternatives and report the effect.

A result that passes numerical checks can still be conceptually wrong. Verify that the source data and class rules measure the requested kind of development.

---

## Minimal reporting template

> **Metric:** [Operational definition of developed land]  
> **Source and date:** [Dataset, version, date, resolution]  
> **Developed classes or criteria:** [Explicit values or rules]  
> **Area of interest:** [Source and denominator definition]  
> **Method:** [Vector union/intersection, categorical pixel count, fractional impervious sum, etc.]  
> **CRS and units:** [Measurement CRS, area units]  
> **Boundary and overlap handling:** [Raster inclusion rule; dissolve/union policy]  
> **Limitations:** [Coverage, classification, resolution, or positional limitations]  
> **Quality checks:** [Range, visual, area-balance, or spot checks performed]