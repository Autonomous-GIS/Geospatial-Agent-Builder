# Python GIS Reference Map Design

## Purpose

Create accurate, legible, reproducible reference maps with Python GIS tools. A reference map helps readers locate places and understand geographic context; it is not primarily designed to communicate a statistical result. Typical content includes boundaries, roads, water, settlements, landmarks, and a highlighted area of interest.

Use this skill when preparing maps for reports, presentations, web publication, or further cartographic review.

## Core principles

1. **Fit the map to its purpose.** Determine the audience, geographic extent, output medium, and level of detail before styling.
2. **Get the geography right.** Confirm coordinate reference systems (CRSs), units, extent, geometry validity, and data provenance.
3. **Establish visual hierarchy.** Emphasize the area of interest and important features; keep contextual layers quieter.
4. **Preserve legibility.** Avoid overcrowding, excessive labels, weak contrast, and detail that will disappear at the final output size.
5. **Make the map interpretable.** Include an informative title, useful legend, scale information where appropriate, data sources, and other essential notes.
6. **Verify both data and appearance.** A successful render is not proof that the map is geographically or cartographically correct.

## Assumptions and inputs

Before mapping, identify or ask for:

- The intended audience and purpose.
- The area of interest (AOI) and desired geographic extent.
- Available vector and raster datasets, their sources, dates, licenses, and expected CRSs.
- Output format, page or image dimensions, resolution, and whether the map must be editable.
- Required map elements, such as labels, legend, north arrow, scale bar, inset, or attribution.
- Whether online basemaps are permitted and whether offline reproduction is required.

Do not silently assume that coordinates are longitude/latitude, that a layer uses the CRS stated in a filename, or that a web tile may be redistributed. If inputs are missing, state assumptions and use a conservative design.

## Recommended Python tools

- **GeoPandas**: vector data reading, CRS handling, spatial operations, and plotting.
- **Shapely**: geometry inspection and operations.
- **pyproj**: CRS metadata and transformations.
- **Matplotlib**: static layouts, legends, annotations, and export.
- **Rasterio**: raster inspection, reprojection, and raster display.
- **Contextily**: optional web-tile basemaps for projected static maps.
- **Cartopy**: maps requiring explicit projections, graticules, or specialized geographic plotting.
- **adjustText**: optional label placement for point labels.

Use established GIS or plotting packages for calculations when possible. Avoid hand-calculating geographic distances, scale bars, or coordinate transformations.

## Workflow

### 1. Define the map’s job

Write a one-sentence statement describing what the map should help its reader find or understand. This determines:

- Which features are necessary.
- Which labels deserve priority.
- How much geographic context to show.
- Whether a locator inset or additional orientation cues are useful.

For a general-purpose reference map, prefer a small number of recognizable contextual layers over a dense stack of data.

### 2. Inspect source data

Read data and check geometry, attributes, CRS, extent, and missing values before styling. Keep source data unchanged; create working copies when transforming or filtering.

```python
import geopandas as gpd

roads = gpd.read_file("roads.gpkg")
places = gpd.read_file("places.gpkg")
aoi = gpd.read_file("area_of_interest.gpkg")

for name, gdf in {"roads": roads, "places": places, "aoi": aoi}.items():
    print(name, len(gdf), gdf.crs, gdf.geom_type.value_counts().to_dict())
    print("bounds:", gdf.total_bounds)
    print("missing geometries:", gdf.geometry.isna().sum())
    print("empty geometries:", gdf.geometry.is_empty.sum())
```

Check that:

- The CRS is present and plausible.
- Coordinates are within plausible ranges for that CRS.
- Geometries are non-empty and of expected types.
- Relevant fields exist and contain usable values.
- Extents overlap as expected.
- Dataset scale and date suit the intended map.

If geometry repair is required, inspect the effects. `make_valid()` (Shapely 2) can change geometry types or split features; do not apply it without checking the result.

### 3. Choose and apply a CRS

CRS selection depends on extent and purpose:

- **Local or regional maps:** use a suitable projected CRS with units appropriate to the area. A local UTM zone can work for many regional maps, but is not universally suitable.
- **Large or continental areas:** choose a projection suited to the region and purpose; consider distortion and whether area, shape, or distance is most important.
- **Global maps:** use a projection chosen for the map’s purpose; do not assume Web Mercator is appropriate for all global views.
- **Web-tile maps:** most tile providers use EPSG:3857. Reproject vector layers to the tile CRS for plotting, but recognize its scale and area distortions.

`set_crs()` assigns or corrects CRS metadata; it **does not** transform coordinates. Use `to_crs()` to transform coordinates.

```python
# Only when the existing coordinates are known to be in EPSG:4326
# but CRS metadata is missing or incorrect:
# places = places.set_crs("EPSG:4326")

target_crs = "EPSG:32610"  # Example only; choose for the actual region.
roads_map = roads.to_crs(target_crs)
places_map = places.to_crs(target_crs)
aoi_map = aoi.to_crs(target_crs)
```

Do not copy an example EPSG code without checking that it suits the mapped region. For global or unusual extents, use a projection selected explicitly for the task.

### 4. Select extent and scale

Derive the view from the AOI or relevant features, then add padding so the map is not cramped. Keep the AOI visible and avoid excessive empty space. When using multiple panels or insets, make the relationship between extents clear.

```python
import numpy as np

xmin, ymin, xmax, ymax = aoi_map.total_bounds
width = xmax - xmin
height = ymax - ymin

pad_x = width * 0.08
pad_y = height * 0.08
extent = (xmin - pad_x, xmax + pad_x, ymin - pad_y, ymax + pad_y)
```

For a point AOI or a single geometry with zero-width or zero-height bounds, set a sensible minimum view width and height rather than multiplying zero by a padding factor.

Scale and detail must agree. Do not show dense local road networks or label every settlement on a small-scale regional map. Filter or generalize data to match the final map scale.

### 5. Establish layer hierarchy

A common drawing order is:

1. Background or subtle water fill.
2. Land or administrative polygons.
3. Minor roads and secondary features.
4. Major roads and important linear features.
5. Place points and landmarks.
6. AOI boundary or highlight.
7. Labels and map furniture.

Use a restrained palette and line-width range. Ensure the AOI is prominent without obscuring the context it is meant to highlight. Use line styles, outlines, or labels in addition to color when accessibility or reproduction in grayscale matters.

Avoid relying on color alone to distinguish essential features. Test contrast against the background and at the intended output size.

### 6. Label selectively

Label only features that help the reader orient themselves. Use a hierarchy such as:

- AOI or principal destination.
- Major settlements and landmarks.
- Important water bodies or routes.
- Secondary places only when space permits.

Use consistent typography, suitable capitalization, and a halo or light buffer when text crosses complex backgrounds. Check for collisions, clipping, obscured symbols, and ambiguity about which feature a label refers to. Automated label placement is a starting point, not a substitute for review.

### 7. Add map elements deliberately

- **Title:** State what and where the map depicts. Avoid generic titles such as “Map.”
- **Legend:** Include only visible, meaningful layers. Use labels readers understand, not database field names.
- **Scale bar:** Add only when the projection and map layout support a meaningful scale. A projected map in linear units is usually easiest. Verify that the displayed units and bar length are correct.
- **North arrow:** Include when orientation is not obvious or when it helps the audience. In projected maps, grid north may differ from true north; do not imply exact true north unless it has been calculated for the map location.
- **Locator inset:** Use for local maps whose position is not obvious. Mark the main-map extent clearly and ensure the inset is not mistaken for a second main panel.
- **Sources and notes:** Record data sources, dates, CRS or projection when relevant, basemap attribution, and any important limitations.

Do not add decorative elements that compete with the map or imply precision that the data does not support.

## Implementation pattern: vector map with Matplotlib

This example provides a basic reusable plotting structure. Replace the CRS, layer names, colors, extent, labels, and layout for the actual map. It assumes the input layers are readable and have been checked.

```python
import geopandas as gpd
import matplotlib.pyplot as plt

# Load data
roads = gpd.read_file("roads.gpkg")
places = gpd.read_file("places.gpkg")
aoi = gpd.read_file("area_of_interest.gpkg")

# Choose a suitable projected CRS for the region.
# EPSG:32610 is only an example, not a universal default.
target_crs = "EPSG:32610"

roads = roads.to_crs(target_crs)
places = places.to_crs(target_crs)
aoi = aoi.to_crs(target_crs)

# Derive a padded extent from the AOI.
xmin, ymin, xmax, ymax = aoi.total_bounds
dx, dy = xmax - xmin, ymax - ymin
pad_x = max(dx * 0.08, 500)  # Minimum padding is in CRS units; adjust as needed.
pad_y = max(dy * 0.08, 500)
extent = (xmin - pad_x, xmax + pad_x, ymin - pad_y, ymax + pad_y)

fig, ax = plt.subplots(figsize=(10, 8), constrained_layout=True)

# Draw layers in deliberate visual order.
roads.plot(ax=ax, color="#b7a99a", linewidth=0.45, alpha=0.8, zorder=2)
places.plot(
    ax=ax,
    color="#273746",
    edgecolor="white",
    linewidth=0.5,
    markersize=22,
    zorder=4,
)
aoi.plot(
    ax=ax,
    facecolor="#f4c95d",
    edgecolor="#9c3d10",
    linewidth=1.8,
    alpha=0.25,
    zorder=3,
)

ax.set_xlim(extent[0], extent[1])
ax.set_ylim(extent[2], extent[3])
ax.set_aspect("equal")
ax.set_axis_off()

ax.set_title("Places and roads near the area of interest", loc="left", fontsize=15)

# Add selected labels only. Replace "name" with the appropriate field.
if "name" in places.columns:
    for _, row in places.iterrows():
        point = row.geometry
        if point is not None and not point.is_empty:
            ax.annotate(
                str(row["name"]),
                (point.x, point.y),
                xytext=(4, 4),
                textcoords="offset points",
                fontsize=8,
                color="#1f2933",
                zorder=5,
            )

fig.text(
    0.01, 0.01,
    "Sources: [insert source and date for each dataset]. "
    "Projection: [insert CRS name].",
    fontsize=7,
    color="#555555",
)

fig.savefig("reference_map.png", dpi=300, bbox_inches="tight", facecolor="white")
fig.savefig("reference_map.pdf", bbox_inches="tight", facecolor="white")
plt.close(fig)
```

Implementation notes:

- Apply filters or scale-dependent generalization before plotting dense layers.
- Set the same extent on every axis in a multi-panel map when comparison requires matching views.
- A fixed minimum padding such as `500` above assumes map units are meters. Adjust it for the chosen CRS or use a relative-only method with special handling for zero-size extents.
- For detailed layouts, use separate axes for the map, legend, inset, and notes rather than positioning everything by trial and error.
- Prefer PDF or SVG for vector output when the map contains vector geometry and text. Use PNG for raster workflows or where required by the destination. Inspect the exported file, not just the notebook display.

## Optional web-tile basemap

Use a tile basemap when it improves orientation and its visual style, coverage, licensing, attribution, and connectivity requirements are acceptable. Tiles are commonly served in EPSG:3857. Reproject overlays to match, and include provider attribution in the final exported map.

```python
# Optional dependency: contextily
import contextily as ctx
import matplotlib.pyplot as plt

# Reproject every plotted overlay to Web Mercator for standard XYZ tiles.
roads_3857 = roads.to_crs("EPSG:3857")
places_3857 = places.to_crs("EPSG:3857")
aoi_3857 = aoi.to_crs("EPSG:3857")

fig, ax = plt.subplots(figsize=(10, 8))

roads_3857.plot(ax=ax, color="#333333", linewidth=0.5, zorder=2)
aoi_3857.boundary.plot(ax=ax, color="#d62728", linewidth=2, zorder=3)

ctx.add_basemap(
    ax,
    source=ctx.providers.CartoDB.Positron,
    attribution=True,
    zorder=1,
)

places_3857.plot(ax=ax, color="#16324f", markersize=20, zorder=4)
ax.set_axis_off()

fig.savefig("reference_map_tiles.png", dpi=300, bbox_inches="tight")
plt.close(fig)
```

Do not assume the example provider is appropriate or that its tiles may be stored, redistributed, or used offline. Check the provider’s current terms and attribution requirements. Tile services may change style, availability, or content over time; use versioned or locally stored sources when reproducibility is required.

## Raster and multi-layer maps

For raster data:

- Inspect CRS, resolution, nodata values, band meaning, and value range before display.
- Reproject raster data only when necessary; resampling can alter values. Select a resampling method suited to the data: nearest neighbor for categorical classes, bilinear or cubic for many continuous surfaces.
- Use a deliberate stretch and color map. Do not let a few extreme values render the whole raster unreadable.
- Check alignment between the raster and vector overlays after reprojection.

For multi-layer maps:

- Limit the number of competing colors and line styles.
- Keep visually dominant layers aligned with the map’s purpose.
- Include a clear legend for symbols that are not self-explanatory.
- Confirm that transparent fills, line widths, and labels remain visible after export.

## Scale bars, insets, and cartographic calculations

Use established cartographic utilities when available, but verify their assumptions and output. A scale bar is only meaningful when its length corresponds to ground distance in the map’s projection and the map’s displayed extent has not been distorted by layout handling. For geographic-coordinate maps, scale varies with location; do not treat degrees as a uniform distance unit.

For a local projected map with meter units, a scale-bar package such as `matplotlib-scalebar` may be suitable. Confirm the CRS units and use its documentation to set the correct conversion and placement. For a nonuniform or large-area projection, consider a projection-aware scale bar or avoid one if it would be misleading.

In a locator inset, use a projection and extent appropriate to the larger region. Highlight the main-map footprint rather than relying on a vague point marker.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Using `set_crs()` to convert coordinates | It changes metadata, not coordinates | Use `to_crs()` for transformation; assign CRS only when known |
| Plotting layers with different CRSs | Features can appear in the wrong place or not overlap | Check every layer’s CRS and reproject to a chosen map CRS |
| Assuming all coordinates are longitude/latitude | Coordinates may be projected or mislabeled | Inspect CRS metadata and coordinate ranges; verify against known locations |
| Choosing a projection without regard to region | Distortion can affect shape, area, distance, and scale | Select a projection for the map’s extent and purpose |
| Using Web Mercator as a universal analytical CRS | It distorts scale and area, especially at high latitudes | Use it for compatible web tiles when useful; choose a suitable projection for analysis and print maps |
| Adding a basemap with no attribution | May violate provider terms and omits source information | Check terms and retain required attribution in the exported layout |
| Labeling every feature | Produces clutter and weakens hierarchy | Filter, rank, and selectively label important features |
| Styling an AOI fill so heavily that context disappears | The highlighted area obscures its surroundings | Use an outline, transparency, or restrained highlight |
| Using arbitrary scale bars or north arrows | Can imply incorrect measurements or orientation | Use projection-aware methods; omit the element if it cannot be made accurate |
| Trusting automatic extent or aspect behavior | Can crop features or distort the map | Set explicit limits and equal map aspect where appropriate |
| Exporting only from a notebook preview | The saved layout may clip labels or change sizing | Open and inspect the final file at its intended size |
| Assuming a successful plot means valid data | Invalid or misprojected data can still render | Validate CRS, bounds, geometries, attributes, and known locations |

## Verification and quality assurance

### Data checks

- Confirm each layer’s CRS, geometry type, bounds, feature count, and key fields.
- Confirm the AOI and context layers overlap where expected.
- Check for empty, missing, or invalid geometries and document repairs.
- Compare a few known locations against a trusted source.
- Check dates, scale suitability, and dataset coverage.
- Preserve source names and provenance in a reproducible record.

### Map checks

- Confirm the AOI is in the intended place and the extent includes necessary context.
- Check that hierarchy is clear at the final output size.
- Look for collisions, clipped labels, obscured symbols, and awkward whitespace.
- Verify legend labels, symbol samples, title, units, notes, and attribution.
- Check contrast and legibility in grayscale or for common color-vision deficiencies where relevant.
- Ensure scale information and orientation cues are accurate for the projection.
- Confirm insets and panels have clear extent relationships.
- Review the exported PNG, PDF, or SVG; do not rely only on an interactive preview.

### Reproducibility checks

- Record input paths or dataset identifiers, source dates, CRS, styling choices, and library versions when the map must be reproduced.
- Avoid reliance on unpinned web services for archival or regulatory maps.
- Save the script or notebook and export a clean final artifact.
- Confirm that the output file exists, has nonzero size, and opens in the intended viewer.

## Expected outcome

A successful reference map should:

- Place the geographic features correctly.
- Show enough context for readers to orient themselves.
- Make the AOI and important features easy to distinguish.
- Remain legible at its intended display or print size.
- Include appropriate title, source information, and map elements.
- Be reproducible from documented data and code, or clearly state limitations where reproducibility is not possible.