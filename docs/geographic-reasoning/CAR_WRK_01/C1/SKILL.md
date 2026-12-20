---
name: coordinated-thematic-mapping
description: Create, review, and validate coordinated thematic maps in Python, especially comparable multi-panel maps, time-series maps, and map series.
---

# Coordinated Thematic Mapping with Python GIS

## Purpose

Use this skill to design and implement thematic maps whose panels are analytically comparable and visually coherent. A coordinated map series uses consistent data definitions, spatial processing, classification, color meaning, geographic framing, and layout wherever comparison depends on them.

Apply this skill to choropleths, proportional-symbol maps, dot-density maps, raster thematic maps, and mixed-panel map layouts. Do not assume every map type is suitable for every variable: choose the visual method based on what the data represent.

## Operating principles

1. **Establish comparability before styling.** Check that values mean the same thing, refer to comparable geographies and time periods, use compatible denominators, and have consistent units.
2. **Make the map’s analytical choices explicit.** Record the statistic, aggregation, classification method and boundaries, geographic level, CRS, and treatment of missing or suppressed data.
3. **Keep visual encoding stable when comparison is intended.** Reuse category colors, classification thresholds, scales, map extents, and symbol rules across relevant panels.
4. **Do not hide data problems with cartography.** Investigate unmatched joins, invalid geometries, missing data, duplicated records, and implausible values before mapping.
5. **Validate the rendered maps.** A script completing successfully does not prove that its output is analytically or visually correct.

## When to use

Use coordinated mapping when the user needs to:

- Compare a variable across places, groups, scenarios, or time periods.
- Create a map series, small multiples, an atlas, or a dashboard.
- Make several maps that must share a visual language.
- Review an existing map series for comparability or correctness.

For a single map, the same data, projection, classification, and visual-design checks still apply.

## Information to establish

Before implementation, identify or state assumptions about:

- **Map purpose:** comparison, exploration, explanation, or monitoring.
- **Geographic unit:** points, lines, polygons, raster cells, or a mixture.
- **Mapped variable:** count, rate, proportion, index, category, or measurement.
- **Comparison dimension:** time, scenario, population group, or region.
- **Geographic coverage:** study area and expected map extent.
- **Units and denominators:** including whether values are totals, rates, or normalized measures.
- **Data status:** missing, suppressed, not applicable, and zero values.
- **Audience and output:** exploratory figure, report, print layout, or web use.
- **Sources and processing:** input datasets, dates, transformations, and joins.

If these are unknown, proceed only with clearly stated assumptions. Do not silently choose a denominator, classification, projection, or missing-data interpretation.

## Key concepts and decisions

### 1. Choose an appropriate thematic representation

- **Choropleth:** best for rates, proportions, densities, and other values that are meaningful for each area. Avoid mapping raw counts by area unless the intended message is the total volume; larger or more populated areas often dominate.
- **Proportional symbols:** useful for counts at points or area centroids when symbol overlap can be managed. Scale symbol *area*, not radius, to the value.
- **Dot density:** useful for communicating the spatial distribution of aggregate counts. A dot is a visual sampling unit, not necessarily an individual observation; explain the dot value and placement assumptions.
- **Graduated line widths or colors:** useful for network measurements such as traffic or flow. Choose a line-width range that remains legible at the final display size.
- **Raster color ramp:** useful for continuous surfaces. Check cell size, resampling, NoData handling, and whether the raster’s resolution supports the intended interpretation.
- **Categorical map:** use a distinct, stable color for each category. Avoid implying an ordered scale where none exists.

Do not use a choropleth for raw counts without explaining the effect of area population or size. Consider a rate, density, or symbol map when that better answers the question.

### 2. Normalize values where needed

For area-to-area comparisons, distinguish:

- Count: `events`
- Rate: `events / population * multiplier`
- Proportion: `part / whole`
- Density: `events / area`

Use a denominator appropriate to the question and population at risk. Confirm numerator and denominator refer to compatible geographies and time periods. Never divide by zero or treat a missing denominator as zero. Document the multiplier for rates, such as per 1,000 residents.

A normalized measure does not eliminate all comparability concerns. Consider population composition, measurement changes, boundary changes, and small denominators.

### 3. Use consistent classification for comparisons

A classification converts numeric values into visual classes. Common choices:

- **Fixed, meaningful thresholds:** best when values have policy, scientific, or operational interpretation.
- **Shared quantile or other data-derived breaks:** useful when the goal is to show relative position across a specified combined dataset. Quantiles may not contain equal counts when values are tied.
- **Equal interval:** useful when absolute numeric differences should be directly visible and the data range supports it.
- **Natural breaks:** can describe clusters in a particular distribution, but map-specific natural breaks make direct cross-panel comparison difficult.
- **Continuous scale:** suitable for continuous measurements when the legend and color ramp are readable and all panels share the same normalization.

For coordinated maps, derive one set of breaks for all panels that are intended to be compared, or use fixed domain thresholds. Do not independently classify each panel unless the purpose is explicitly to show within-panel rank or distribution. If breaks differ, label that clearly and do not imply direct color equivalence.

Check for duplicate quantile thresholds, extreme outliers, skew, and classes with very few or no observations. Do not let a classification algorithm decide the analytical meaning of a map without review.

### 4. Select colors that support interpretation

- Use **sequential** light-to-dark ramps for ordered values from low to high.
- Use **diverging** ramps for values meaningfully above and below a reference point, such as zero or a target. Center the scale on that reference point.
- Use **qualitative** palettes for unordered categories.
- Use a muted but distinct missing-data style; do not encode missing data as zero.
- Keep a category’s color stable across maps.
- Check color-vision accessibility, contrast, grayscale legibility, and expected print conditions.
- Avoid rainbow ramps for ordered numeric data: their uneven perceptual steps can imply false boundaries.

Keep map fill, boundary lines, basemaps, labels, and annotations from competing for attention.

### 5. Align geographic framing and scale

For map panels intended for comparison, use a consistent CRS, geographic extent, aspect, and panel dimensions. A shared extent helps readers compare spatial patterns; a separate close-up may be useful for detail, but label it as such.

Choose a CRS appropriate to the location and purpose:

- Use an appropriate projected CRS for local or regional measurement, distance, area, and most conventional map layouts.
- For global maps, select a projection suited to the intended geographic comparison and acknowledge its distortions.
- Do not calculate planar area or distance in a geographic CRS unless the method explicitly accounts for it.

Set a dataset’s CRS only when its existing coordinate reference system is known. `set_crs` assigns CRS metadata; it does **not** transform coordinates. Use `to_crs` to reproject.

### 6. Treat geographic units and boundaries consistently

Maps can change when areal units change (the modifiable areal unit problem). Check for boundary revisions across time. If boundaries differ, consider harmonizing values to a common geography, using a defensible crosswalk, or clearly warning that apparent change may partly reflect boundary change.

Do not assume spatial aggregation is equivalent to a simple join. When aggregating point or polygon data, check spatial predicates, boundary cases, overlap, and whether records can be assigned more than once.

## Recommended workflow

### Step 1: Inspect inputs

Use GeoPandas for vector data and Rasterio for raster data. Inspect:

- Geometry types, feature count, CRS, bounds, and validity.
- Attribute names, types, units, missingness, and plausible ranges.
- Key uniqueness and null values in join fields.
- Whether each panel uses the same geography and measurement definition.
- Data provenance, date, and any limitations.

For large or complex data, inspect representative samples as well as summary statistics.

### Step 2: Prepare data and joins

- Use stable identifiers rather than display names for joins.
- Normalize key formats deliberately (for example, string type and leading zeros); do not indiscriminately strip or alter identifiers.
- Check the join cardinality and report unmatched keys on both sides.
- Validate the resulting row count and geometry count.
- Aggregate records to the mapped geography before plotting when required.
- Keep zero, missing, suppressed, and not-applicable values distinct.

A left join from the geographic reference layer is often appropriate for mapping, but verify that unmatched polygons are truly expected and do not automatically interpret unmatched records as zero.

### Step 3: Clean geometry conservatively

Check invalid, empty, and unexpected geometries. Repair only when appropriate, preserve the original data, and record the method. Geometry repair can change topology or feature counts; compare before and after. For overlays and spatial joins, verify the intended geometry predicates and CRS.

Do not reproject by merely relabeling a CRS. Confirm the source CRS first.

### Step 4: Decide shared visual rules

Before generating panels, define and record:

- Shared variable definition and units.
- Shared classification method and exact break values, or shared continuous normalization.
- Palette and category-to-color mapping.
- Missing and suppressed-data appearance.
- CRS, extent, aspect, and map scale policy.
- Boundary, label, and annotation styles.

If panels intentionally differ in one of these rules, make that difference explicit in the map or caption.

### Step 5: Render and review

Render at the intended output size and format. Review the complete figure, not only a cropped panel. Check legibility, panel alignment, legends, titles, units, source notes, and missing-data cues. Reopen saved output files to confirm they were written correctly.

## Python implementation guidance

Typical tools:

- **GeoPandas:** vector reading, attributes, CRS handling, joins, and plotting.
- **Pandas / NumPy:** data checks, aggregation, and classification.
- **Matplotlib:** layouts, legends, color normalization, annotations, and export.
- **Shapely:** geometry operations and validation.
- **PyProj:** CRS definitions and coordinate transformations.
- **Rasterio:** raster reading, masks, reprojection, and writing.
- **mapclassify:** optional classification methods; inspect resulting bins and use shared bins for comparable panels.

Prefer explicit, reproducible code over relying on defaults that may vary by library version. Save the classification breaks, CRS, data source, and processing choices with the output.

### Example: comparable choropleth panels with shared bins

This pattern assumes each GeoDataFrame is already joined to the same polygon geography, uses the same projected CRS, and contains a numeric field with the same definition and units. Replace the example breaks and labels with thresholds justified for the task.

```python
import numpy as np
import matplotlib.pyplot as plt
import geopandas as gpd
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

# Example inputs: one GeoDataFrame per period, each with a "rate" field.
maps = [gdf_period_1, gdf_period_2, gdf_period_3]
titles = ["Period 1", "Period 2", "Period 3"]

if len(maps) != len(titles) or not maps:
    raise ValueError("Provide one title per non-empty map list.")

target_crs = maps[0].crs
if target_crs is None:
    raise ValueError("Input CRS is missing; determine the source CRS first.")

for i, gdf in enumerate(maps):
    if gdf.crs is None:
        raise ValueError(f"Map {i} has no CRS.")
    if gdf.crs != target_crs:
        raise ValueError("Reproject all maps to a common CRS before plotting.")
    if "rate" not in gdf:
        raise ValueError(f"Map {i} has no 'rate' field.")

# Example thresholds: (-inf, 5], (5, 10], (10, 20], (20, inf).
# Use thresholds appropriate to the mapped measure.
edges = [-np.inf, 5, 10, 20, np.inf]
labels = ["≤ 5", "> 5–10", "> 10–20", "> 20"]
colors = ["#f1eef6", "#bdc9e1", "#74a9cf", "#0570b0"]

cmap = ListedColormap(colors)
norm = BoundaryNorm(np.arange(len(colors) + 1) - 0.5, cmap.N)

# Validate numeric values and create class codes. Missing values remain missing.
for gdf in maps:
    values = gdf["rate"]
    if not np.issubdtype(values.dtype, np.number):
        raise TypeError("'rate' must be numeric.")
    codes = np.digitize(values.to_numpy(), edges[1:-1], right=True)
    codes = codes.astype(float)
    codes[values.isna().to_numpy()] = np.nan
    gdf["map_class"] = codes

# Shared extent, with a modest margin.
bounds = np.vstack([gdf.total_bounds for gdf in maps])
xmin, ymin = bounds[:, :2].min(axis=0)
xmax, ymax = bounds[:, 2:].max(axis=0)
dx, dy = xmax - xmin, ymax - ymin
pad_x = 0.03 * dx if dx else 1
pad_y = 0.03 * dy if dy else 1

fig, axes = plt.subplots(
    1, len(maps),
    figsize=(5 * len(maps), 5),
    constrained_layout=True
)
axes = np.atleast_1d(axes)

for ax, gdf, title in zip(axes, maps, titles):
    gdf.plot(
        column="map_class",
        ax=ax,
        cmap=cmap,
        norm=norm,
        linewidth=0.25,
        edgecolor="white",
        missing_kwds={
            "color": "#d9d9d9",
            "edgecolor": "white",
            "label": "No data",
        },
    )
    ax.set_xlim(xmin - pad_x, xmax + pad_x)
    ax.set_ylim(ymin - pad_y, ymax + pad_y)
    ax.set_aspect("equal")
    ax.set_title(title)
    ax.set_axis_off()

legend_items = [
    Patch(facecolor=color, edgecolor="none", label=label)
    for color, label in zip(colors, labels)
]
legend_items.append(
    Patch(facecolor="#d9d9d9", edgecolor="none", label="No data")
)
fig.legend(
    handles=legend_items,
    loc="lower center",
    ncol=len(legend_items),
    frameon=False,
    title="Rate (units per stated denominator)",
)

fig.savefig("coordinated_maps.png", dpi=300, bbox_inches="tight")
```

Notes on this pattern:

- The bins are shared because they are defined once and applied to every panel. Change them only for a justified analytical reason.
- The map class codes are internal plotting values; the legend shows meaningful value ranges and units.
- Confirm edge semantics. This example assigns values on a threshold to the lower class because `np.digitize(..., right=True)` is used. Adjust the method and legend if different interval closure is required.
- Do not use the example thresholds or units without validating them against the actual data.
- If panels use different geometries, the combined extent aligns their framing but does not make their geographic units equivalent.
- For a continuous map, use the same `Normalize(vmin=..., vmax=...)` or suitable diverging normalization for all panels, and add one shared colorbar. Do not autoscale each panel independently when readers are expected to compare colors.

### Example: shared continuous normalization

```python
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

cmap = "viridis"
norm = Normalize(vmin=0, vmax=100, clip=False)  # Replace with justified limits.

fig, axes = plt.subplots(1, len(maps), figsize=(5 * len(maps), 5))
axes = np.atleast_1d(axes)

for ax, gdf, title in zip(axes, maps, titles):
    gdf.plot(
        column="measure",
        ax=ax,
        cmap=cmap,
        norm=norm,
        legend=False,
        missing_kwds={"color": "#d9d9d9", "edgecolor": "white"},
    )
    ax.set_title(title)
    ax.set_axis_off()

mappable = ScalarMappable(norm=norm, cmap=cmap)
mappable.set_array([])
fig.colorbar(mappable, ax=axes.tolist(), label="Measure (units)")
```

Choose limits that support the intended comparison. Values outside limits may be clipped or appear at endpoint colors, depending on the normalization and plotting implementation; inspect and disclose this behavior. For a diverging scale, set a meaningful center, often with `TwoSlopeNorm`, and use a diverging palette.

## Layout and communication

- Provide a clear title that states the subject and geographic or temporal scope.
- Label legends with the variable, units, and class intervals. Avoid unlabeled numeric codes.
- Explain rates, denominators, index definitions, and non-obvious classification choices in notes or captions.
- Include data sources and relevant dates.
- Distinguish no data, suppressed data, and zero in the map or accompanying note.
- Use a scale bar or reference geography when useful. A north arrow is not required for every map.
- Avoid adding a basemap by default: it can obscure thematic content, introduce licensing or attribution requirements, and complicate visual comparison.
- Include projection information where it matters to interpretation.
- Match final figure size and resolution to the intended report, print, or screen use.

## Common errors and prevention

| Error | Why it matters | Prevention |
|---|---|---|
| Using `set_crs` to transform coordinates | Coordinates remain unchanged and may be mislocated | Identify the source CRS, then use `to_crs` for transformation |
| Comparing independently classified panels | The same color can represent different values | Apply shared thresholds or shared normalization |
| Mapping raw counts as a choropleth without context | Large or populous areas can appear more important | Consider a rate, density, or symbol map; explain the choice |
| Treating missing or suppressed values as zero | Changes summary statistics and visual meaning | Preserve and style these states separately |
| Joining on names alone | Spelling, case, and naming changes create bad matches | Use stable identifiers and audit unmatched keys |
| Ignoring join duplication | Duplicated rows can inflate counts or distort plots | Check key uniqueness and join cardinality |
| Mismatched units or time periods | Panels may not measure the same thing | Verify metadata, definitions, and denominators before comparison |
| Setting a CRS without knowing the source CRS | Produces incorrect locations while appearing valid | Resolve the source CRS from authoritative metadata |
| Using area or distance in unsuitable CRS | Can produce distorted measurements | Use an appropriate projected or geodesic method |
| Allowing outliers to flatten most of a color ramp | Important variation becomes hard to see | Inspect distributions and choose defensible limits; disclose clipping or transformations |
| Making every panel a different extent | Reduces visual comparability | Use a common extent unless a clearly labeled detail view is needed |
| Hiding boundaries under heavy lines or basemaps | Reduces thematic legibility | Use restrained outlines and minimal background detail |
| Repairing geometries without checking changes | Repair may alter shapes or topology | Preserve originals and compare feature counts, areas, and geometry types |
| Trusting a legend generated from defaults | Labels, bins, and units may be unclear or inconsistent | Construct and review a shared, explicit legend |
| Saving a figure without inspecting it | Cropping, clipping, missing labels, or empty panels may go unnoticed | Reopen the saved artifact at its intended display size |

## Verification and quality assurance

### Data and analysis checks

- Confirm every input has a known CRS and that all layers used together are correctly transformed.
- Confirm each panel’s variable definition, units, time period, denominator, and geography are comparable.
- Check missing, suppressed, zero, non-finite, and out-of-range values separately.
- Confirm join counts, key uniqueness, unmatched identifiers, and expected row counts.
- Check duplicate records before aggregation and verify aggregation logic on a small sample.
- Review classification edges, interval closure, class counts, and values outside the intended range.
- Confirm that the same visual value means the same thing across all panels intended for comparison.
- Check geometry validity, empty features, and unexpected geometry types.

### Visual checks

- Confirm all panels use the intended CRS, extent, orientation, and dimensions.
- Check that colors and symbols are reused consistently.
- Verify that the legend communicates thresholds, units, reference values, and missing-data meaning.
- Look for clipped or overlapping labels, symbols, boundaries, legends, and annotations.
- Check legibility at the actual output size, in grayscale where appropriate, and for color-vision accessibility.
- Confirm that no panel is empty, unexpectedly shifted, or dominated by an accidental outlier.
- Reopen exported files and confirm resolution, aspect ratio, transparency, and cropping.

### Expected outcome

A successful result is a reproducible set of maps that:

- Uses defensible data processing and an appropriate thematic representation.
- Makes intended cross-panel comparisons valid and visually clear.
- Communicates units, classification, sources, and missing-data status.
- Has consistent, readable framing and styling.
- Includes enough recorded assumptions and processing details for another analyst to reproduce and audit it.

## What to report

When delivering maps or code, summarize:

- Input data and geographic unit.
- Variable definition, units, normalization, and aggregation.
- CRS and any transformations.
- Classification or normalization method and exact breaks or limits.
- Treatment of missing, suppressed, zero, and out-of-range values.
- Join and geometry checks performed.
- Output files, format, and resolution.
- Any assumptions, known limitations, or comparability caveats.