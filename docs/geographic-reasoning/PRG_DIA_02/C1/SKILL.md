# Raster Zonal Statistics in Python

## Purpose

Use this skill to calculate and validate statistics from raster cells inside vector zones, such as administrative boundaries, watersheds, parcels, or habitat polygons.

Zonal statistics are not defined by the statistic alone. The result also depends on the raster grid, coordinate systems, pixel-selection rule, NoData handling, weighting method, and statistic definition. Record these choices with every result.

## When to use

Apply this workflow when you need to:

- Summarize a continuous raster (for example, elevation, temperature, or population density) by polygon.
- Summarize a categorical raster (for example, land-cover classes) by polygon.
- Compare results across zones, bands, time steps, or rasters.
- Produce statistics that must be reproducible and auditable.

First decide whether ordinary pixel-based zonal statistics are appropriate. Use a fractional-coverage or area-weighted method when partial pixel overlap or unequal pixel area materially affects the question.

## Core concepts

### Raster grid and coordinate systems

A raster is defined by its CRS, affine transform, dimensions, and pixel values. The affine transform maps pixel rows and columns to coordinates. A zone must be expressed in the raster’s CRS before rasterization or masking.

- Reproject **vectors** to the raster CRS for ordinary zonal statistics.
- Do not reproject or resample the raster merely to make the CRS match unless the analysis calls for it. Resampling changes values and can alter results.
- A missing CRS is not a safe basis for automatic reprojection. Stop and establish the correct CRS.
- Pixel size and area depend on the CRS. Degrees are not ground distances; a geographic CRS usually does not give a constant cell area.

### Pixel inclusion rules

The selected cells depend on how the zone is rasterized:

- **Center-based selection** includes pixels whose centers fall inside the zone. This is a common default.
- **All-touched selection** includes every pixel touched by the zone. It generally selects more cells, especially for narrow or small polygons.
- **Fractional coverage** weights pixels by the proportion of their area covered by the zone.

Center-based and all-touched results are not interchangeable. Record the rule, and use the same rule across comparisons.

### NoData, masks, and valid observations

NoData is not the same as zero. A valid zero must contribute to statistics; masked or NoData cells must not.

Rasters may encode invalid pixels using a NoData value, an internal mask, or both. Read through the raster’s mask where possible and also exclude non-finite values (`NaN`, `+inf`, `-inf`) when appropriate. A statistic’s count should mean the number of valid, selected raster cells—not the number of all cells geometrically intersected.

### Statistic definitions

For selected valid values \(x_i\):

- `count`: number of values
- `sum`: \(\sum_i x_i\)
- `mean`: arithmetic mean
- `min`, `max`: extrema
- `median`: 50th percentile
- `std`: specify population (`ddof=0`) or sample (`ddof=1`) standard deviation

For categorical data, use counts or proportions per class and, if useful, a mode. Do not interpret category codes as continuous measurements or report their arithmetic mean as if it were meaningful. Define how ties in the mode are handled.

### Scale and offset

Raster files may store encoded values with scale and offset metadata. If the intended measurements are physical values, compute:

\[
\text{value} = \text{stored value} \times \text{scale} + \text{offset}
\]

Check the raster metadata and units. Many GIS libraries return stored values rather than automatically applying scale and offset.

### Ordinary versus area-weighted statistics

Ordinary zonal statistics give each selected pixel equal weight. This may be suitable for equal-area grids and questions about the distribution of pixel values. It is not automatically suitable for estimating a zone-wide mean when cell areas vary.

For fractional coverage, let \(f_i\) be the fraction of pixel \(i\) covered by the zone. A coverage-weighted mean is:

\[
\bar{x} = \frac{\sum_i x_i f_i}{\sum_i f_i}
\]

If pixel ground areas \(a_i\) vary, use weights \(w_i=f_i a_i\) instead. Consider what values represent:

- For an **intensive variable** (such as temperature), a weighted mean is often relevant.
- For a **per-cell total** (an extensive quantity), multiplying by coverage fraction may be appropriate, but only if the raster’s semantics support that interpretation.
- For a **density**, a total may require multiplying by the covered ground area, with consistent area units.

Use a fractional-coverage or exact-extraction implementation when boundary pixels, unequal cell areas, or area-weighted estimates matter. Do not assume that `all_touched=True` is equivalent to fractional weighting.

## Recommended workflow

1. **Inspect inputs.** Check raster CRS, transform, dimensions, band count, data type, NoData/mask, scale/offset, units, and resolution. Check vector CRS, geometry types, null geometries, and validity.
2. **Define the question.** Choose the band, statistic, pixel inclusion rule, treatment of NoData, weighting method, and standard-deviation convention.
3. **Align vector coordinates.** Reproject zones to the raster CRS. Do not silently guess a CRS.
4. **Handle geometry issues deliberately.** Fix invalid geometries only with an explicit, documented policy; geometry repair can change boundaries. Skip or flag empty geometries.
5. **Calculate statistics.** Use a library for a standard workflow or a windowed implementation for explicit control.
6. **Preserve provenance.** Keep a stable zone identifier and record the raster, band, CRS, inclusion rule, weighting method, units, and software choices.
7. **Validate results.** Check counts and values, and compare a small known case against an independent calculation.

## Library choices

### `rasterstats`

Use `rasterstats.zonal_stats` for common polygon-to-raster summaries. It supports standard statistics, a NoData value, and an `all_touched` option. Confirm the installed version’s behavior and options, especially when masks, scale/offset metadata, or nonstandard NoData conventions matter.

```python
from rasterstats import zonal_stats

results = zonal_stats(
    zones,                 # GeoDataFrame or supported vector input
    "values.tif",
    stats=["count", "min", "max", "mean", "sum"],
    all_touched=False,
    nodata=-9999,          # Set only when this is the raster's actual NoData value
)
```

Do not supply a guessed NoData value. If the raster uses an internal mask or more complex metadata, verify that the library handles it as expected.

### `rasterio` and `geopandas`

Use `rasterio` with `geopandas` when you need explicit control of pixel selection, raster masks, scale/offset, or returned fields. A windowed implementation avoids reading the entire raster for every zone.

### Fractional-coverage extraction

Use a tool designed for exact or fractional extraction, such as `exactextract`, when partial pixel coverage should contribute proportionally or when performance on large vector/raster datasets is important. Confirm the tool’s weighting semantics and output definitions. “Exact” generally refers to coverage calculation relative to the raster grid, not to the accuracy of the source data or polygon boundaries.

## Controlled windowed implementation

This example calculates common continuous-value statistics for each feature. It uses a center-based rule by default, excludes masked and non-finite cells, applies band scale/offset, and returns `None` for statistics when a zone has no valid selected cells.

```python
import numpy as np
import rasterio
import geopandas as gpd
from rasterio.errors import WindowError
from rasterio.features import geometry_mask, geometry_window


def zonal_stats_windowed(
    zones: gpd.GeoDataFrame,
    raster_path: str,
    *,
    band: int = 1,
    id_col: str | None = None,
    all_touched: bool = False,
) -> list[dict]:
    """
    Calculate per-zone count, min, max, mean, sum, median, and population std.

    Pixel inclusion is center-based when all_touched=False and all-touched
    when all_touched=True. All returned statistics exclude raster-masked and
    non-finite values. Raster scale and offset are applied to valid values.
    """
    if zones.crs is None:
        raise ValueError("Zones have no CRS; establish the correct CRS first.")

    output = []

    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("Raster has no CRS; establish the correct CRS first.")
        if not 1 <= band <= src.count:
            raise ValueError(f"Band must be between 1 and {src.count}.")

        zones_in_raster_crs = zones.to_crs(src.crs)
        scale = src.scales[band - 1]
        offset = src.offsets[band - 1]

        for feature_index, row in zones_in_raster_crs.iterrows():
            geom = row.geometry
            zone_id = row[id_col] if id_col is not None else feature_index

            result = {
                "zone_id": zone_id,
                "count": 0,
                "min": None,
                "max": None,
                "mean": None,
                "sum": None,
                "median": None,
                "std": None,  # Population standard deviation (ddof=0)
            }

            if geom is None or geom.is_empty:
                output.append(result)
                continue
            if not geom.is_valid:
                raise ValueError(
                    f"Invalid geometry for zone {zone_id!r}; "
                    "repair it explicitly and document the policy."
                )

            try:
                window = geometry_window(src, [geom])
            except WindowError:
                # Zone does not overlap the raster.
                output.append(result)
                continue

            data = src.read(band, window=window, masked=True)
            inside = geometry_mask(
                [geom],
                out_shape=data.shape,
                transform=src.window_transform(window),
                all_touched=all_touched,
                invert=True,
            )

            raw_values = np.asarray(data.data, dtype=np.float64)
            valid = (
                inside
                & ~np.ma.getmaskarray(data)
                & np.isfinite(raw_values)
            )

            values = raw_values[valid] * scale + offset
            values = values[np.isfinite(values)]

            if values.size:
                result.update({
                    "count": int(values.size),
                    "min": float(np.min(values)),
                    "max": float(np.max(values)),
                    "mean": float(np.mean(values)),
                    "sum": float(np.sum(values)),
                    "median": float(np.median(values)),
                    "std": float(np.std(values, ddof=0)),
                })

            output.append(result)

    return output
```

Example use:

```python
zones = gpd.read_file("zones.gpkg")
stats = zonal_stats_windowed(
    zones,
    "values.tif",
    band=1,
    id_col="zone_id",
    all_touched=False,
)
```

### Notes about this implementation

- `read(..., masked=True)` uses the raster band’s masking information. Check the source metadata if mask behavior is uncertain.
- The code returns raw statistics in the raster band’s units after applying scale and offset. It does not convert units.
- It does not calculate fractional-coverage or ground-area-weighted statistics.
- Overlapping zones are processed independently; the same pixel can contribute to more than one zone.
- A zone outside the raster, or a zone with no valid selected pixels, returns `count=0` and `None` for the other statistics.
- Large numbers of complex polygons may benefit from batching, spatial indexing, or a specialized extraction library.

## Categorical rasters

For class rasters, calculate class counts and proportions among valid selected cells:

\[
p_k = \frac{\text{count of class }k}{\text{valid selected cell count}}
\]

Decide whether to return all classes, only known classes, or a selected subset. Treat class codes as labels. Confirm that masked, reserved, and background codes are not accidentally counted as classes. If reporting a mode, define a deterministic tie policy.

## Common errors and remedies

| Error or symptom | Likely cause | Remedy |
|---|---|---|
| Empty or implausible results | Vector and raster CRSs differ, or a CRS is missing | Check CRS metadata; reproject the vector to the raster CRS only when both CRSs are known |
| Unexpectedly high count | `all_touched=True`, large zones, or overlapping zones | Confirm the inclusion rule and inspect selected cells |
| Unexpectedly low count | Center-based selection, narrow polygons, NoData, or boundary alignment | Compare center-based and all-touched results; inspect masks and a small map |
| Zero values disappear or affect results incorrectly | Zero was confused with NoData, or NoData was guessed | Inspect raster metadata; exclude only actual invalid cells |
| Mean or sum is in an unexpected range | Scale/offset not applied, wrong band, or units misunderstood | Inspect band metadata and document value units |
| Different results across tools | Different inclusion rules, NoData handling, masks, definitions, or versions | Match settings; compare selected-cell counts on a test zone |
| Results vary with projection or grid | Raster was reprojected/resampled, or cells have unequal ground area | Use the intended grid; use an appropriate area-weighted method if required |
| Invalid-geometry exceptions or inconsistent boundaries | Invalid or empty input geometries | Validate, repair under a documented policy, and report affected zones |
| Statistics exist but `count` is zero, or vice versa | Different meanings of count or inconsistent masking | Check library definitions and verify counts against a direct cell selection |
| Very slow processing | Entire raster is repeatedly read, or there are many complex zones | Use windowed reads, spatial filtering, batching, or a specialized extraction tool |

## Verification and quality checks

1. **Check spatial metadata.** Confirm raster and vector CRS, raster extent, pixel size, band, and units. Ensure zones overlap the expected part of the raster.
2. **Inspect a small map.** Plot a few zones over the raster, including their boundaries and selected cell centers. This is especially useful for narrow polygons and small zones.
3. **Use a synthetic test.** Create a small raster with known values and a simple polygon. Manually identify selected cells and verify count, sum, mean, minimum, and maximum.
4. **Compare inclusion rules.** Run a few zones with both center-based and all-touched selection. Differences should be explainable by boundary pixels.
5. **Check count bounds.** Counts should be nonnegative. A zero count should have null statistics. For a polygon, a count that appears inconsistent with its area and raster resolution warrants inspection.
6. **Check statistic invariants.** For nonempty zones, `min <= mean <= max`; `sum` should equal `mean * count` up to floating-point rounding; standard deviation should be nonnegative.
7. **Recompute selected values independently.** For a small zone, compare the tool output to values selected directly from the raster mask.
8. **Compare implementations carefully.** When comparing libraries, match the CRS, band, inclusion rule, NoData and mask treatment, scale/offset, and statistic definitions.
9. **Record provenance.** Save the raster path or identifier, band, zone ID field, CRS, inclusion rule, weighting method, NoData policy, units, statistics, software/library versions, and any geometry repairs.

## Expected outcome

A reliable zonal-statistics result includes, at minimum, a stable zone identifier and the requested statistic or statistics. Preferably, it also includes the valid-cell count and enough metadata to reproduce the calculation. Interpret results only in light of the chosen raster grid, pixel-selection rule, NoData policy, and weighting method.