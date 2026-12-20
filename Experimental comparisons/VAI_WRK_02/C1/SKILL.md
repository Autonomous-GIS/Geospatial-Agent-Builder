---
name: raster-coverage-assessment
description: Assess how completely one or more rasters cover an area of interest, including nominal footprints, valid-data coverage, gaps, overlaps, and optional quality-filtered or temporal coverage, using Python GIS tools.
---

# Raster Coverage Assessment

## Purpose

Use this skill to determine whether raster data covers a specified area of interest (AOI), how much of that area contains usable pixels, and where coverage gaps or overlaps occur.

Coverage can mean several different things. State which one is being measured before calculating:

1. **Nominal footprint coverage** — area inside a raster’s spatial extent, regardless of pixel values or masks.
2. **Valid-data coverage** — area represented by pixels marked valid by the raster’s masks and NoData metadata.
3. **Quality-filtered coverage** — valid-data coverage after applying additional criteria, such as cloud, saturation, or classification flags.
4. **Collection coverage** — coverage by the union of multiple rasters, with overlapping areas counted once.
5. **Temporal coverage** — spatial coverage evaluated separately by date, time interval, or required observation count.

Do not report nominal footprint coverage as usable-data coverage. A raster can have a large footprint but contain substantial NoData, cloud, or otherwise unusable areas.

## When to Use

Apply this skill when asked to:

- Measure the fraction or area of an AOI covered by raster data.
- Find gaps in a raster or raster collection.
- Compare coverage among datasets, dates, bands, or processing versions.
- Determine whether a raster product is complete enough for an analysis.
- Produce a coverage summary and, when useful, a coverage or gap map.

## Core Concepts

### Raster grid and footprint

A raster grid is defined by its coordinate reference system (CRS), dimensions, and affine transform. The transform maps pixel coordinates to map coordinates. Raster extent is not necessarily the same as the AOI, and a raster’s bounding rectangle is not always its true footprint: rotated grids may have a non-axis-aligned footprint.

When reporting a footprint, use the raster’s four outer corners transformed to map coordinates. Use a bounding box only when an approximate rectangular extent is explicitly sufficient.

### Validity and NoData

A pixel is not necessarily valid just because its stored value is nonzero or looks plausible. Validity may be indicated by:

- A NoData value in the raster metadata.
- An internal or external GDAL mask.
- An alpha band.
- A per-band mask.
- A QA band or application-specific quality rule.
- Non-finite values such as `NaN` or infinity.

Use the mask associated with the band being assessed. `dataset_mask()` can combine bands according to GDAL mask rules and may not reflect the intended validity of a specific band. If analysis requires multiple bands, explicitly define whether a pixel is valid when **all** required bands are valid or when **any** are valid.

A value of zero is valid unless the data’s metadata or documented semantics say otherwise. Do not assume zero means NoData.

### AOI coverage

Coverage fraction is commonly defined as:

\[
\text{coverage fraction}
=
\frac{\text{area of AOI containing usable raster data}}
{\text{area of AOI}}
\]

A pixel-count ratio is an approximation to this area ratio. It is most defensible when the raster is in an appropriate projected CRS, pixels have approximately equal area, and the same rasterization rule is used for numerator and denominator.

### Pixel inclusion rule

Rasterizing a polygon requires a boundary rule:

- `all_touched=False` generally includes pixels whose centers lie inside the polygon. It is often appropriate for a consistent, reproducible sampling estimate.
- `all_touched=True` includes every pixel touched by the polygon. It can overestimate coverage along boundaries, especially for narrow or small AOIs.

Use the same rule for valid and total pixel counts. Record the choice. Neither rule computes exact polygon–pixel intersection area.

### Area and CRS

Do not calculate area in geographic degrees and treat it as square metres or another planar area unit. For area reporting, use an appropriate projected CRS, preferably an equal-area CRS for regional or continental work. For global or very large areas, use geodesic area or a suitable equal-area projection.

Reproject AOI geometries into the raster CRS before rasterizing them. Reprojecting vector geometry does not change the raster grid.

## Recommended Workflow

1. **Clarify the question.** Identify the AOI, raster bands, dates, validity rules, requested area units, and whether the result is per-raster or for a union of rasters.
2. **Inspect inputs.** Check CRS, transform, dimensions, bands, NoData, masks, data type, resolution, and bounds.
3. **Validate the AOI.** Confirm its CRS, geometry validity, and nonzero area. Repair invalid geometries when appropriate and document the repair.
4. **Choose the coverage definition.** Distinguish footprint from valid-data and quality-filtered coverage.
5. **Choose a measurement grid and boundary rule.** For a single raster, its grid is a natural choice. For multiple rasters, select or construct one target grid before combining coverage.
6. **Calculate coverage.** Mask AOI pixels, apply validity and optional quality rules, and calculate counts or areas.
7. **Inspect spatial results.** Map valid coverage and gaps; do not rely solely on a summary percentage.
8. **Verify the result.** Check assumptions, counts, edge cases, and an independent sample or calculation.
9. **Report methods and limitations.** Include the coverage definition, CRS, pixel rule, validity rules, and whether area is exact or estimated.

## Python Implementation

### Pixel-based AOI coverage for one raster band

The following function computes a rasterized pixel-count coverage fraction. It uses the selected band’s mask, excludes non-finite floating-point values, transforms AOI geometries into the raster CRS, and reads only a window around the AOI.

```python
import numpy as np
import rasterio
from rasterio.errors import WindowError
from rasterio.features import geometry_mask, geometry_window
from shapely.geometry import mapping


def band_coverage_by_pixel(
    raster_path,
    aoi,
    band=1,
    all_touched=False,
    quality_mask=None,
):
    """
    Estimate AOI coverage for one raster band using rasterized pixel counts.

    Parameters
    ----------
    raster_path : str or path-like
        Input raster path.
    aoi : GeoDataFrame or GeoSeries
        AOI geometries with a defined CRS.
    band : int
        One-based raster band number.
    all_touched : bool
        Pixel inclusion rule passed to rasterio.features.geometry_mask.
    quality_mask : callable or None
        Optional callable receiving (values, window, src) and returning a
        boolean array where True means acceptable. It must return the same
        shape as values.

    Returns
    -------
    dict
        Pixel counts and an estimated coverage fraction. The fraction is
        based on rasterized pixels, not exact polygon–pixel intersection area.
    """
    if aoi.crs is None:
        raise ValueError("AOI CRS is undefined.")
    if aoi.empty:
        raise ValueError("AOI contains no features.")

    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError("Raster CRS is undefined.")
        if not 1 <= band <= src.count:
            raise ValueError(f"Band must be between 1 and {src.count}.")

        aoi_in_raster_crs = aoi.to_crs(src.crs)
        geometries = [
            geom
            for geom in aoi_in_raster_crs.geometry
            if geom is not None and not geom.is_empty
        ]
        if not geometries:
            raise ValueError("AOI has no non-empty geometries.")

        shapes = [mapping(geom) for geom in geometries]

        try:
            window = geometry_window(src, shapes, boundless=False)
        except WindowError:
            return {
                "total_pixels": 0,
                "valid_pixels": 0,
                "coverage_fraction": None,
                "status": "AOI does not overlap raster",
            }

        values = src.read(band, window=window)
        raster_valid = src.read_masks(band, window=window) > 0

        # A mask may not exclude every non-finite value, depending on the
        # source and metadata. Exclude these explicitly for floating data.
        if np.issubdtype(values.dtype, np.floating):
            raster_valid &= np.isfinite(values)

        inside_aoi = geometry_mask(
            shapes,
            out_shape=values.shape,
            transform=src.window_transform(window),
            invert=True,
            all_touched=all_touched,
        )

        if quality_mask is not None:
            acceptable = np.asarray(
                quality_mask(values, window, src),
                dtype=bool,
            )
            if acceptable.shape != values.shape:
                raise ValueError("quality_mask returned an array with the wrong shape.")
            raster_valid &= acceptable

        total_pixels = int(np.count_nonzero(inside_aoi))
        valid_pixels = int(np.count_nonzero(inside_aoi & raster_valid))

        fraction = (
            valid_pixels / total_pixels
            if total_pixels > 0
            else None
        )

        return {
            "total_pixels": total_pixels,
            "valid_pixels": valid_pixels,
            "coverage_fraction": fraction,
            "status": "ok" if total_pixels > 0 else "AOI contains no rasterized pixels",
            "band": band,
            "raster_crs": src.crs.to_string(),
            "all_touched": all_touched,
        }
```

Example:

```python
import geopandas as gpd

aoi = gpd.read_file("study_area.gpkg")

result = band_coverage_by_pixel(
    "imagery.tif",
    aoi,
    band=1,
    all_touched=False,
)

print(result)
```

**Interpretation:** the returned fraction is the share of rasterized AOI pixels considered valid. It is not an exact area fraction. Small AOIs, narrow geometries, coarse pixels, or complex boundaries can make the rasterization approximation material.

### Applying a quality mask

A quality mask should return `True` for acceptable pixels. Its meaning depends on the product’s QA documentation. Do not infer QA bit meanings from band names alone.

```python
def acceptable_pixels(values, window, src):
    # Illustrative only: replace with product-specific rules.
    # For example, values could be paired with a separately read QA band.
    return np.isfinite(values) & (values >= 0)
```

When QA is in another band, read that band using the same window and grid, decode its documented bit fields, and return a boolean array aligned to the assessed band. Document each exclusion rule.

## Assessing Footprint Coverage

Footprint coverage answers whether the raster grid spatially reaches the AOI, without examining valid pixels. It is useful for inventory checks and initial screening, but can overstate usable coverage.

For a non-rotated raster, bounds can provide a quick approximate screen. For a precise footprint geometry, construct a polygon from the raster’s outer pixel corners:

```python
from shapely.geometry import Polygon

def raster_footprint(src):
    transform = src.transform
    corners = [
        transform * (0, 0),
        transform * (src.width, 0),
        transform * (src.width, src.height),
        transform * (0, src.height),
    ]
    return Polygon(corners)
```

Transform the footprint to the AOI’s CRS before calculating intersections. For area percentages, calculate both intersection and AOI areas in an appropriate area-measurement CRS. A footprint intersection does not account for internal NoData holes.

## Multiple Rasters and Mosaics

### Union coverage

Do not add per-file covered areas when files overlap; that double-counts overlap. To measure collection coverage:

1. Define a common target grid: CRS, transform, width, and height.
2. Transform or warp each source’s **validity mask** to that grid using nearest-neighbour semantics.
3. Combine valid masks with logical OR for “covered by at least one.”
4. Combine with logical AND for “covered by every required source,” if that matches the question.
5. Apply the AOI mask and calculate coverage once on the common grid.

Choose the target grid deliberately. A reference raster is often appropriate, but may omit other sources’ extents or impose an unsuitable resolution. Ensure its extent includes the intended assessment area.

Do not combine arrays from rasters with different transforms or CRSs as though their array indices referred to the same locations. Resampling raster values can change data; for coverage assessment, warp masks or footprints rather than values unless value resampling is specifically required.

### Gaps and overlaps

A coverage mask can support gap mapping:

- **Gap within AOI:** AOI pixel is false in the union coverage mask.
- **Overlap:** pixel is valid in two or more source masks.
- **Source count:** sum each source’s boolean validity mask on the common grid.
- **Coverage by requirement:** count valid dates, sensors, or required bands per pixel and compare with a specified threshold.

For large datasets, process in spatial windows or tiles rather than loading every full raster into memory. Keep the target grid identical across tiles and handle tile boundaries consistently.

## Area-Based Coverage

Pixel counts are often sufficient for a quick, reproducible estimate. For area-based results:

- Use an equal-area projected CRS appropriate to the study area, or geodesic area methods where appropriate.
- If pixels have unequal ground area, weight valid pixels by their ground area rather than treating all pixels equally.
- Recognize that pixel-centre or all-touched rasterization approximates AOI boundaries.
- For exact or high-accuracy area, intersect the AOI with valid pixel areas or polygonize valid regions and compute the geometric intersection in an area-appropriate CRS. This may be expensive for large rasters; tiled processing and geometry simplification may be needed, with accuracy effects documented.

A projected CRS does not automatically make area calculations accurate. Check its units, distortion, intended area of use, and suitability for the study region.

## Assumptions to State

A reproducible coverage result should state, as applicable:

- Whether coverage means footprint, valid data, quality-filtered data, or collection union.
- AOI source, geometry handling, and CRS.
- Raster source, band or bands, date, and grid.
- How NoData, masks, alpha, `NaN`, and QA values are treated.
- Whether multi-band validity requires all bands or any band to be valid.
- Target grid for multi-raster comparison and any mask-warping method.
- Pixel inclusion rule (`all_touched` setting).
- Area measurement CRS and area method.
- Whether results are pixel-count estimates or exact/geodesic area measurements.

If any of these are unknown, flag the result as conditional rather than silently choosing an interpretation.

## Common Errors and How to Avoid Them

| Error | Why it matters | Prevention |
|---|---|---|
| Using raster bounds as usable coverage | Bounds include NoData and may not represent a rotated grid’s actual footprint. | Separate footprint from valid-data coverage; use the band mask. |
| Assuming zero is NoData | Legitimate zero values may be incorrectly discarded. | Check metadata and product documentation. |
| Ignoring masks or QA bands | Cloud, fill, saturation, or invalid pixels may be counted as covered. | Inspect masks and apply documented quality rules. |
| Using the dataset-wide mask for a specific band | Its mask semantics may combine bands differently from the assessment’s needs. | Use the selected band’s mask and define multi-band logic explicitly. |
| Mixing CRSs | Geometry masking and area calculations become spatially wrong. | Confirm both CRS values and transform the AOI before rasterizing. |
| Calculating area in degrees | Degree-squared values are not physical area and vary spatially. | Use an appropriate projected or geodesic area method. |
| Counting overlapping scenes twice | The summed area can exceed the AOI. | Combine coverage masks by union on one common grid. |
| Combining arrays from unaligned rasters | Matching array indices may represent different locations. | Warp masks to a documented common grid first. |
| Treating pixel count as exact AOI area | Boundary pixels are only approximated by rasterization. | Report the method as an estimate or compute geometric intersections. |
| Inconsistent edge rules | Numerator and denominator can use different pixel sets. | Use one pixel inclusion rule for both. |
| Ignoring floating-point non-finite values | `NaN` or infinity may be treated as valid in some workflows. | Explicitly exclude non-finite values where appropriate. |
| Silently repairing invalid AOI geometry | Repair can change the area or shape being assessed. | Validate, repair only when justified, and record the change. |

## Expected Outcomes

A coverage assessment should produce:

- A numerical coverage fraction and, where justified, covered and total area.
- Counts of total AOI pixels and valid AOI pixels for pixel-based methods.
- A clear status for no-overlap or zero-rasterized-pixel cases; avoid returning a misleading zero fraction when the denominator is zero.
- Optionally, a raster or vector layer identifying covered pixels, gaps, source counts, or overlap.
- A concise methods record describing the coverage definition and key assumptions.

Use unambiguous labels, for example:

- `valid_pixel_fraction`
- `nominal_footprint_area_fraction`
- `quality_filtered_area_fraction`
- `union_coverage_fraction`

Avoid reporting only “coverage” without defining it.

## Verification and Quality Checks

Before accepting results:

1. **Check metadata.** Confirm the raster CRS, transform, dimensions, band count, NoData value, and masks. Check AOI CRS and geometry validity.
2. **Check spatial overlap.** Verify that raster and AOI overlap. A zero-pixel result may mean no overlap, an AOI smaller than the pixel grid, or a CRS/geometry problem.
3. **Check count invariants.** Ensure `0 <= valid_pixels <= total_pixels`. A non-empty denominator should produce a fraction in `[0, 1]`.
4. **Inspect validity semantics.** Read representative pixel values alongside their mask values. Confirm that known NoData, cloud, or fill pixels are excluded and legitimate zero values are retained.
5. **Visually inspect a map.** Overlay the AOI, raster footprint, valid-data mask, and resulting gaps. Check boundary alignment and unexpected holes.
6. **Test a small known case.** Use a small AOI or raster tile where the included and excluded pixel counts can be checked manually.
7. **Compare edge rules.** For boundary-sensitive AOIs, compare `all_touched=False` and `all_touched=True`. A large difference indicates that the result is sensitive to rasterization and resolution.
8. **Cross-check area results.** Compare pixel-count estimates with a suitable area-weighted or geometric method when area accuracy matters.
9. **Check multi-raster alignment.** Confirm target CRS, transform, dimensions, and resampling of masks before computing a union or overlap.
10. **Preserve provenance.** Record input paths or identifiers, software versions, parameters, and any geometry or QA processing.

A result is credible when its definition is explicit, its spatial grid and masks are handled consistently, its counts satisfy basic invariants, and its mapped coverage agrees with the intended interpretation.