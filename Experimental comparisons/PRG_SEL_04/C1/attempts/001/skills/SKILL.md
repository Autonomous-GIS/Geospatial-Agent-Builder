# Raster Class Summaries in Python GIS

## Purpose

Use this skill to calculate and validate summaries of categorical raster values within polygon zones. Typical outputs include per-zone class pixel counts, percentages, and area estimates.

Apply it to questions such as:

- How many pixels of each land-cover class occur in each region?
- What proportion of valid pixels in each polygon belong to each class?
- How much area does each raster class cover within each zone?

This skill assumes the raster contains discrete class codes. It does **not** treat continuous measurements as classes unless they have first been reclassified.

## Core concepts

### Raster classes and nodata

- A categorical raster stores class codes as pixel values; a separate legend may map codes to names.
- Nodata, masked pixels, and non-finite values are not classes and must be excluded from counts and denominators.
- Do not use approximate equality or floating-point rounding to combine categorical values unless the data specification explicitly requires it. Prefer integer-coded class rasters.
- Keep the class code in the results. Add class names through a documented lookup table, and retain unknown codes rather than silently dropping them.

### Zones and rasterization

A zonal summary determines which pixels belong to each polygon. The pixel inclusion rule affects results:

- **Default (`all_touched=False`)**: generally selects pixels whose centers fall within the geometry. This is a common, reproducible default for area summaries.
- **`all_touched=True`**: selects every pixel touched by a geometry. This can be useful for narrow or small features but tends to increase counts and may increase overlap between zones.
- Choose and report one rule. Do not compare summaries made with different rules as if they were equivalent.

When polygons overlap, the same raster pixels can be counted in multiple zones. This is correct for independent per-zone summaries, but totals across zones will then double-count shared pixels.

### Counts, percentages, and area

For a zone with \(N\) valid included pixels, class \(k\) has count \(n_k\):

- `pixel_pct = 100 * n_k / N`
- `class_area = n_k * pixel_area` when pixel area is constant
- `area_pct = 100 * class_area / total_valid_area`

For a projected, constant-area grid, area percentages and pixel percentages are equal. For a geographic grid, or another grid where ground pixel area varies, counts are not area-weighted: use a suitable equal-area grid or calculate per-pixel ground areas.

The valid-pixel denominator is usually the right denominator for a raster class summary. It is **not** necessarily the same as the polygon’s geometric area: raster coverage, polygon boundaries, nodata, and the pixel inclusion rule can all make them differ.

## Recommended workflow

1. **Inspect inputs**
   - Check raster band, dimensions, data type, nodata and mask, transform, bounds, and CRS.
   - Check polygon geometry, identifiers, and CRS.
   - Confirm that the raster is categorical and that its class-code legend is known.

2. **Align coordinate systems**
   - Reproject the zones to the raster CRS before rasterizing them.
   - If the raster must be reprojected, use nearest-neighbor resampling for class codes. Bilinear and cubic resampling create values that are not valid categories.
   - Reprojection can change class counts; record it and avoid unnecessary resampling.

3. **Choose the inclusion and area rules**
   - Set `all_touched` explicitly.
   - Decide whether results need pixel counts only, map-plane area, or ground-area weighting.
   - For accurate area measurement, use a suitable equal-area projected raster or a documented per-pixel ground-area calculation.

4. **Calculate class counts**
   - Apply the polygon mask and raster nodata/mask together.
   - Count only valid pixels.
   - Calculate percentages using valid included pixels as the denominator.

5. **Report coverage and validate**
   - Retain a coverage table so zones with no valid pixels are not confused with zones that were omitted.
   - Check invariants such as count totals and percentage sums.
   - Record CRS, band, inclusion rule, nodata treatment, and area method with the output.

## Reference implementation

The following implementation processes one raster band and returns:

1. A **long-form class summary**, with one row per observed class in each zone.
2. A **zone coverage table**, with one row per input zone, including zones with no valid raster pixels.

Dependencies: `rasterio`, `numpy`, `pandas`, `geopandas`, and `pyproj`.

```python
from __future__ import annotations

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.errors import WindowError
from rasterio.features import geometry_mask
from rasterio.features import geometry_window
from rasterio.windows import transform as window_transform
from pyproj import CRS as PyprojCRS


def projected_pixel_area_m2(raster_crs, transform) -> float:
    """
    Return the planar area of a pixel in square metres.

    This is only appropriate for projected CRSs with usable linear-unit
    conversion factors. It is map-plane area; it is not automatically
    ground area unless the projection and use case justify that assumption.
    """
    crs = PyprojCRS.from_wkt(raster_crs.to_wkt())
    if not crs.is_projected:
        raise ValueError(
            "Raster CRS is not projected. Use an equal-area projected grid "
            "or calculate ground area per pixel."
        )

    axes = crs.axis_info
    if len(axes) < 2:
        raise ValueError("Could not determine projected CRS axis units.")

    factors = [
        axes[0].unit_conversion_factor,
        axes[1].unit_conversion_factor,
    ]
    if any(factor is None for factor in factors):
        raise ValueError("Could not convert projected CRS units to metres.")

    # Determinant of the affine transform's 2x2 pixel-to-map linear component.
    pixel_area_map_units2 = abs(
        transform.a * transform.e - transform.b * transform.d
    )
    return pixel_area_map_units2 * factors[0] * factors[1]


def summarize_raster_classes_by_zone(
    raster_path: str,
    zones: gpd.GeoDataFrame,
    zone_id: str,
    *,
    band: int = 1,
    all_touched: bool = False,
    calculate_area: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Count categorical raster values within polygon zones.

    Parameters
    ----------
    raster_path:
        Path to a raster readable by rasterio.
    zones:
        Polygon GeoDataFrame. Its CRS must be set.
    zone_id:
        Column containing a non-null, unique identifier for each zone.
    band:
        One-based raster band number.
    all_touched:
        If False, use the default center-based rasterization rule.
        If True, include all pixels touched by each geometry.
    calculate_area:
        If True, calculate map-plane pixel area in square metres.
        Requires a projected raster CRS. This does not guarantee ground-area
        accuracy; use an appropriate equal-area projection for that purpose.

    Returns
    -------
    summary:
        Long-form table with one row per observed zone/class combination.
        Zones with no valid pixels have no class rows; see coverage.
    coverage:
        One row per input zone with valid pixel count, valid area if requested,
        and a status of "ok" or "no_valid_pixels".
    """
    if zone_id not in zones.columns:
        raise KeyError(f"Zone identifier column not found: {zone_id!r}")
    if zones.crs is None:
        raise ValueError("Zones have no CRS; assign the correct CRS before use.")
    if zones[zone_id].isna().any():
        raise ValueError(f"Zone identifier column {zone_id!r} contains nulls.")
    if zones[zone_id].duplicated().any():
        raise ValueError(
            f"Zone identifier column {zone_id!r} must be unique."
        )

    summary_records = []
    coverage_records = []

    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("Raster has no CRS.")
        if band < 1 or band > src.count:
            raise ValueError(
                f"Band must be between 1 and {src.count}; got {band}."
            )

        if calculate_area:
            pixel_area_m2 = projected_pixel_area_m2(src.crs, src.transform)
        else:
            pixel_area_m2 = None

        working_zones = zones.to_crs(src.crs)

        for _, row in working_zones.iterrows():
            zid = row[zone_id]
            geom = row.geometry

            if geom is None or geom.is_empty:
                coverage_records.append({
                    zone_id: zid,
                    "valid_pixel_count": 0,
                    "valid_area_m2": 0.0 if calculate_area else None,
                    "status": "empty_geometry",
                })
                continue

            if not geom.is_valid:
                raise ValueError(
                    f"Invalid geometry for zone {zid!r}. Repair or review "
                    "the geometry before summarizing."
                )

            try:
                window = geometry_window(src, [geom.__geo_interface__])
            except WindowError:
                coverage_records.append({
                    zone_id: zid,
                    "valid_pixel_count": 0,
                    "valid_area_m2": 0.0 if calculate_area else None,
                    "status": "outside_raster",
                })
                continue

            data = src.read(band, window=window, masked=True)
            local_transform = window_transform(window, src.transform)

            inside = geometry_mask(
                [geom.__geo_interface__],
                out_shape=data.shape,
                transform=local_transform,
                all_touched=all_touched,
                invert=True,
            )

            values = np.asarray(data.data)
            valid = inside & ~np.ma.getmaskarray(data)

            # Be defensive with floating-point rasters: NaN and infinities
            # must not become class values, even if not masked by the dataset.
            if np.issubdtype(values.dtype, np.floating):
                valid &= np.isfinite(values)

            selected = values[valid]
            valid_count = int(selected.size)
            valid_area = (
                valid_count * pixel_area_m2 if calculate_area else None
            )

            coverage_records.append({
                zone_id: zid,
                "valid_pixel_count": valid_count,
                "valid_area_m2": valid_area,
                "status": "ok" if valid_count else "no_valid_pixels",
            })

            if not valid_count:
                continue

            class_values, counts = np.unique(selected, return_counts=True)

            for class_value, count in zip(class_values, counts):
                count = int(count)
                class_area = (
                    count * pixel_area_m2 if calculate_area else None
                )
                summary_records.append({
                    zone_id: zid,
                    "class_value": class_value.item()
                    if hasattr(class_value, "item")
                    else class_value,
                    "class_pixel_count": count,
                    "valid_pixel_count": valid_count,
                    "pixel_pct": 100.0 * count / valid_count,
                    "class_area_m2": class_area,
                    "valid_area_m2": valid_area,
                    "area_pct": (
                        100.0 * class_area / valid_area
                        if calculate_area and valid_area
                        else None
                    ),
                })

    summary = pd.DataFrame(
        summary_records,
        columns=[
            zone_id,
            "class_value",
            "class_pixel_count",
            "valid_pixel_count",
            "pixel_pct",
            "class_area_m2",
            "valid_area_m2",
            "area_pct",
        ],
    )
    coverage = pd.DataFrame(
        coverage_records,
        columns=[
            zone_id,
            "valid_pixel_count",
            "valid_area_m2",
            "status",
        ],
    )

    return summary, coverage
```

### Implementation notes

- The example assumes one polygon feature per unique zone ID. Dissolve features first if several geometries should represent one zone.
- The code rejects invalid geometries rather than silently repairing them. Geometry repair can alter boundaries and should be an explicit, documented preprocessing decision.
- A projected CRS is required when `calculate_area=True`. The code calculates pixel area from the affine transform and CRS unit conversions. This is **map-plane area**. Use an equal-area projection or a more appropriate area method when the analysis requires ground-area accuracy.
- Rotated or sheared grids are handled by the affine determinant in the pixel-area calculation.
- The example emits only classes observed in each zone. To include absent classes with zero counts, reindex the results against a documented list of expected class codes after calculation.
- The function reprojects the zones in memory to the raster CRS; it does not write a reprojected dataset.
- Large numbers of zones can make per-zone processing slow. For large workloads, consider block-based aggregation or a specialized zonal-statistics workflow, while preserving the same CRS, masking, and pixel-inclusion decisions.

## Alternative methods

### `rasterstats`

`rasterstats.zonal_stats(..., categorical=True)` can quickly produce per-polygon class-count dictionaries and is useful for straightforward categorical summaries.

Use it when its supported options match the analysis. Independently confirm:

- CRS alignment and any reprojection behavior.
- The selected pixel inclusion rule.
- How nodata and masks are handled.
- How zones with no valid pixels are represented.
- Whether area weighting is needed.

Categorical counts alone do not produce area-weighted summaries for grids with varying ground pixel area.

### Direct rasterization and NumPy

Rasterize each zone to a mask and count values using NumPy when you need explicit control over masks, class handling, or validation. This is the approach demonstrated above.

### Block-based processing

When there are many zones or very large rasters, avoid repeatedly reading overlapping per-zone windows if it becomes a bottleneck. A block-based design can read raster tiles once, determine zone membership for each tile, and aggregate counts. It must still define how overlaps are handled and use the same `all_touched` policy consistently.

## Common errors and how to avoid them

- **CRS mismatch:** A valid-looking overlay can still be wrong if polygon coordinates are interpreted in the raster CRS without reprojection. Check CRS metadata and reproject zones before masking.
- **Missing or incorrect CRS metadata:** Do not guess or assign a CRS based only on coordinates. Confirm the source CRS; then assign metadata only if it is known.
- **Counting nodata as a class:** Use the raster mask and nodata metadata. Also exclude non-finite floating-point values.
- **Using bilinear or cubic resampling on classes:** These methods create values that may not exist in the class legend. Use nearest neighbor for categorical data.
- **Using the wrong denominator:** State whether percentages are among valid included pixels, all polygon pixels, or polygon geometric area. These are different measures.
- **Assuming pixel percentage is always area percentage:** This is not generally true for geographic grids or grids with varying ground pixel area.
- **Ignoring boundary rules:** `all_touched=True` and center-based selection can produce different results, especially for narrow zones, small zones, and coarse rasters.
- **Comparing overlapping zones as a partition:** Overlapping zones count shared pixels more than once. Do not expect their combined totals to equal a raster-wide total.
- **Silently dropping no-data zones:** Preserve a coverage or status table so empty, non-overlapping, and fully masked zones are visible.
- **Treating continuous rasters as categorical:** Define and document class breaks before calculating class summaries.
- **Assuming a class legend is complete:** Preserve unexpected values and flag them for review rather than discarding them.

## Expected outcomes

The class summary is a long-form table. A typical row represents one observed class in one zone and includes:

- Zone identifier.
- Raster class code.
- Class pixel count.
- Total valid pixel count for that zone.
- Pixel percentage.
- Class area and valid area when area calculation is enabled.
- Area percentage when area calculation is enabled.

The coverage table includes every input zone and identifies cases such as:

- `ok`: valid raster pixels were summarized.
- `no_valid_pixels`: the zone intersects the raster but contains no valid selected pixels.
- `outside_raster`: the zone does not overlap the raster.
- `empty_geometry`: the zone geometry is empty or missing.

Class names can be joined afterward using a lookup keyed by class code.

## Verification checklist

### Input checks

- Confirm the raster CRS, transform, dimensions, band, nodata value, and mask.
- Confirm the zone CRS, geometry validity, and unique, non-null identifiers.
- Inspect a map overlay of raster bounds and zones.
- Check that raster values match the intended class legend.

### Numerical checks

For every zone with `valid_pixel_count > 0`:

1. Class counts must be non-negative integers.
2. The sum of `class_pixel_count` across observed classes must equal the zone’s `valid_pixel_count`.
3. `pixel_pct` should sum to approximately 100%, allowing for floating-point rounding.
4. If using constant-area pixels, summed class areas should equal `valid_area_m2`, within floating-point tolerance.
5. `area_pct` should sum to approximately 100% when area calculation is enabled.

Example:

```python
if not summary.empty:
    counts_by_zone = summary.groupby("zone_id")["class_pixel_count"].sum()
    valid_by_zone = (
        coverage.set_index("zone_id")["valid_pixel_count"]
        .reindex(counts_by_zone.index)
    )
    assert (counts_by_zone == valid_by_zone).all()

    pct_by_zone = summary.groupby("zone_id")["pixel_pct"].sum()
    assert np.allclose(pct_by_zone.to_numpy(), 100.0, atol=1e-6)
```

If the identifier column is not named `zone_id`, substitute its actual name in the checks.

### Independent spot checks

- Create a small synthetic categorical raster with known class values and nodata pixels. Summarize a polygon whose selected pixels can be counted by hand.
- Compare a few zones against an independent implementation or a GIS desktop tool configured with the same CRS, nodata, and pixel-inclusion rule.
- Review narrow polygons and boundary cases separately; they are most sensitive to `all_touched` and rasterization conventions.
- For area-sensitive work, test a known area or compare against a trusted equal-area or geodesic calculation.

Always record the raster source, band, zone source, class legend, CRS, pixel inclusion rule, nodata treatment, and area method alongside the results.