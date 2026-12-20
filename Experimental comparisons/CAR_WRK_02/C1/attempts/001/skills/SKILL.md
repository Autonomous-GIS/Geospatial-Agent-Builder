---
name: comparative-gis-map-design
description: Design, implement, and validate fair, legible comparative maps with Python GIS tools. Use for comparing places, time periods, categories, or spatial patterns across one or more maps.
---

# Comparative GIS Map Design

## Purpose

Create maps that support valid visual comparison, not merely maps that look similar. A comparative map should make clear:

- **What** is being compared: locations, time periods, groups, or variables.
- **How** values are measured and normalized.
- **Where** the data applies and at what spatial scale.
- **How** colors, symbols, class boundaries, map extent, and projection support comparison.
- **What uncertainties or limitations** affect interpretation.

Use this skill for choropleths, proportional-symbol maps, dot maps, raster comparisons, change maps, bivariate maps, and small-multiple layouts.

---

## Core principles

1. **Make the comparison fair.** Keep classification, color meaning, extent, projection, scale, and symbol rules consistent when the purpose is direct comparison.
2. **Map the right quantity.** Counts and rates answer different questions. Normalize only when the analytical question calls for it.
3. **Respect the data’s spatial meaning.** Check geometry, spatial units, temporal coverage, resolution, and boundary changes before mapping.
4. **Use visual channels deliberately.** Color hue, lightness, size, shape, and position should have clear, interpretable roles.
5. **Do not hide analytical choices.** Explain classification, normalization, units, missing values, and time periods in the map or accompanying notes.
6. **Validate the output.** Check data joins, ranges, legends, layout, and exported files programmatically and visually.

---

## Choose a comparison method

| Analytical question | Suitable design | Main cautions |
|---|---|---|
| How does a value vary across areas? | Choropleth for rates, proportions, or comparable indices | Avoid mapping raw totals for unequal-area or unequal-population units unless totals are the intended subject |
| Where are the largest or smallest values? | Choropleth with a defensible, clearly labeled classification | Class breaks can change the apparent pattern |
| How do values differ between two times? | Two-panel small multiples with shared scales, or a difference map | Shared scales are essential for direct visual comparison; difference maps require a meaningful zero |
| Where did values increase or decrease? | Diverging change map centered at zero | Distinguish absolute change from percentage change |
| How are events distributed? | Dot density, points, or a point-pattern map | Dots may represent a count rather than an exact location; address overplotting and privacy |
| How does a continuous surface vary? | Raster panels or a carefully aligned raster difference | Ensure identical CRS, resolution, extent, and resampling assumptions |
| How do two variables co-occur? | Bivariate choropleth or paired panels | Bivariate legends are harder to read; use only when both dimensions matter |
| How does a distribution vary by area? | Small multiples, boxplots, or maps paired with distribution summaries | A map alone may conceal within-area variation |

### Choose the change measure deliberately

For values \(x_1\) and \(x_2\):

- **Absolute change:** \(x_2 - x_1\). Use when the number of units gained or lost matters and values share comparable units.
- **Percent change:** \(100 \times (x_2 - x_1) / x_1\). Use when relative growth matters. Define treatment for zero or near-zero baselines.
- **Percentage-point change:** difference between two percentages, expressed in percentage points. Do not label this as percent change.
- **Standardized change:** a z-score or other standardized measure. Use only when the comparison question supports standardization and explain the reference distribution.
- **Index change:** change in an explicitly defined index. Document its construction and scale.

A percent change can be unstable when the baseline is small. A large absolute change can coexist with a small percent change, and vice versa. Choose the measure based on the question, not on which produces the most visually dramatic map.

---

## Comparison design choices

### Small multiples

Use small multiples when readers need to compare spatial patterns across two or more panels, such as years or groups.

Keep constant when direct comparison is intended:

- Geographic extent and map projection.
- Map size and aspect ratio.
- Variable definition and units.
- Classification method and class boundaries.
- Color meaning, symbol scale, and missing-data treatment.
- Scale bars or other scale references, if used.

A shared scale may make one panel appear visually uniform when values are concentrated in a narrow range. That is usually preferable for direct comparison; explain the choice. If each panel has its own scale, label that clearly and do not invite direct color comparison.

### Difference maps

Use a difference map when direction and magnitude of change are central. Use a diverging color scheme with a neutral midpoint at zero and symmetric limits where possible. Label the mapped quantity and units, such as “change in residents, 2010–2020” or “percentage-point change.”

Do not use a difference map if:

- The two measures are not comparable.
- Boundaries, populations, definitions, or methods changed materially without reconciliation.
- The baseline is zero or close to zero and the proposed metric is percent change.
- A single difference value would conceal an important distributional or temporal pattern.

### Bivariate maps

Use a bivariate map only when simultaneous co-occurrence matters. Define both variables, classes, and the color combination in an explicit legend. Check that combinations remain distinguishable in grayscale or for common forms of color-vision deficiency. If the legend is difficult to understand, use two aligned maps instead.

---

## Recommended workflow

### 1. Clarify the analytical question

Before coding, establish:

- The geographic units or study area.
- The variables, time periods, and comparison groups.
- Whether the intended comparison is absolute, relative, categorical, or distributional.
- The target audience and output medium: screen, print, report, or web.
- Whether the maps must be comparable across separate figures or reports.
- Any requirements for projection, branding, accessibility, or reproducibility.

Do not infer that a visual difference represents a real-world change until data definitions and collection methods have been checked.

### 2. Inspect and prepare the data

Check:

- Coordinate reference systems (CRS) and geometry validity.
- Duplicate, missing, or unmatched geographic identifiers.
- Variable types, units, ranges, and missing-value conventions.
- Whether the same areas and boundaries exist in every time period.
- Whether the data represent counts, rates, proportions, indices, or estimates.
- Whether population denominators, exposure periods, or survey methods changed.
- Raster resolution, nodata values, alignment, and resampling history.

Use stable identifiers for joins. Do not rely on row order or display names unless they are known to be unique and stable.

### 3. Calculate comparison measures

Create analytical fields before styling. Retain original fields and name derived fields clearly, for example:

- `rate_per_1000`
- `change_abs`
- `change_pct`
- `change_pp`

Document formulas and denominator definitions. Handle division by zero explicitly; represent undefined values as missing or a separately explained category rather than silently converting them to zero.

### 4. Select a defensible scale and classification

Decide whether values will be shown as:

- Continuous values with a continuous color scale.
- Ordered classes with fixed or data-derived breakpoints.
- Categories with distinct hues.
- Proportional symbols with a defined size mapping.

For comparative panels, calculate class boundaries from a common reference set, such as the pooled observations across all panels, or set meaningful fixed boundaries. Do not independently classify each panel when viewers are expected to compare colors directly.

### 5. Design the map

Set the CRS, extent, visual hierarchy, color palette, linework, labels, legend, title, notes, and panel alignment. Minimize decorative features that compete with the comparison. Use direct labels or annotations when they clarify an important feature, not as a substitute for a readable legend.

### 6. Export and verify

Export at the intended size and resolution. Reopen or inspect the exported file. Confirm that text, legend, north arrow or scale bar where needed, boundaries, and map panels are not clipped or obscured.

---

## Data preparation with GeoPandas

Typical packages include:

- `geopandas` for vector data and spatial joins.
- `pandas` and `numpy` for tabular calculations.
- `matplotlib` for static maps and layouts.
- `mapclassify` for classification schemes.
- `rasterio` and `rioxarray` for rasters.
- `pyproj` through GeoPandas or directly for CRS operations.
- `contextily` for optional web basemaps.
- `cartopy` for cartographic projections and graticules.
- `PyQGIS` for workflows requiring QGIS rendering or project integration.

Install and version packages according to the environment. Do not assume a particular package version or that online basemap access is available.

### Basic inspection and join pattern

```python
import geopandas as gpd
import pandas as pd

areas = gpd.read_file("areas.gpkg")
values = pd.read_csv("values.csv")

# Replace "area_id" with a stable, documented key.
assert areas["area_id"].notna().all()
assert values["area_id"].notna().all()
assert not values["area_id"].duplicated().any()

areas["area_id"] = areas["area_id"].astype(str).str.strip()
values["area_id"] = values["area_id"].astype(str).str.strip()

merged = areas.merge(
    values,
    on="area_id",
    how="left",
    validate="one_to_one",
    indicator=True,
)

print(merged["_merge"].value_counts())
print("CRS:", merged.crs)
print("Invalid geometries:", (~merged.geometry.is_valid).sum())
print(merged["value"].describe())
```

Investigate unmatched records instead of silently dropping them. The correct merge validation may be `one_to_many` or `many_to_one` when the data design requires it; choose it deliberately.

### Geometry and CRS checks

```python
if merged.crs is None:
    raise ValueError("Input geometries have no CRS; establish it from source metadata.")

if (~merged.geometry.is_valid).any():
    # Repair only after checking the source and intended geometry behavior.
    merged["geometry"] = merged.geometry.make_valid()

# Reproject for the intended mapping or measurement task.
map_data = merged.to_crs("EPSG:XXXX")  # Replace with an appropriate CRS.
```

`set_crs()` assigns CRS metadata; it does **not** transform coordinates. Use `to_crs()` to reproject. Choose a projection appropriate to the region, map purpose, and measurement. For area or distance calculations, use a suitable projected or equal-area CRS rather than assuming longitude and latitude are planar units.

Geometry repair can alter features or create multipart geometries. Inspect repaired results and preserve the original data when provenance matters.

### Normalization and change calculations

```python
import numpy as np

# Example: count per 1,000 population.
denominator = merged["population"]
merged["rate_per_1000"] = np.where(
    denominator > 0,
    merged["count"] / denominator * 1000,
    np.nan,
)

# Example: absolute and percent change, after aligning records by stable ID.
comparison = time1[["area_id", "value"]].merge(
    time2[["area_id", "value"]],
    on="area_id",
    how="outer",
    suffixes=("_t1", "_t2"),
    validate="one_to_one",
)

comparison["change_abs"] = comparison["value_t2"] - comparison["value_t1"]
comparison["change_pct"] = np.where(
    comparison["value_t1"] > 0,
    100 * comparison["change_abs"] / comparison["value_t1"],
    np.nan,
)
```

The example deliberately leaves zero and negative baselines undefined for percent change. Adapt the rule to the data and disclose it. For rates, confirm that numerator and denominator refer to compatible populations, periods, and geographic units.

---

## Classification and color

### Classification options

- **Fixed thresholds:** Use when classes have substantive meaning or maps must remain comparable over time. Document units and thresholds.
- **Quantiles:** Place similar numbers of observations in each class. Useful for ranking, but class widths vary and ties can prevent equal counts.
- **Equal interval:** Divide the numeric range evenly. Simple to explain, but outliers may compress most observations.
- **Natural breaks (Jenks):** Find groups within a dataset. Useful for describing a particular distribution, but breakpoints can differ between panels and should not be independently applied for direct comparisons.
- **Standard deviation:** Emphasize distance from a mean. Appropriate only when the mean and spread are meaningful and communicated.
- **Continuous scale:** Preserve detail when the audience can interpret a continuous legend and the data support it.

Never select a classification solely because it makes the map appear more balanced. Inspect the data distribution, class counts, and map result together.

### Color guidance

- Use **sequential** light-to-dark schemes for ordered values progressing from low to high.
- Use **diverging** schemes for values with a meaningful midpoint, such as zero change.
- Use **qualitative** hues for unordered categories.
- Avoid rainbow palettes for ordered data.
- Keep identical color meanings across comparable panels.
- Ensure the lightest and darkest classes remain distinguishable over the map background.
- Use a neutral, clearly named style for missing or unavailable data; do not equate missing with zero.
- Check legibility in grayscale and with a color-vision simulation or accessible palette when feasible.

Choose colors based on both semantic meaning and perceptual contrast. A red color does not inherently mean danger, loss, or increase unless the legend and context establish that meaning.

---

## Static small-multiple example with Matplotlib

This example assumes each input is a GeoDataFrame with the same geographic units, a comparable numeric field, and a shared CRS. Replace example field names and values.

```python
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm
from matplotlib.cm import ScalarMappable

panels = [
    ("Period 1", data_t1),
    ("Period 2", data_t2),
]
field = "rate_per_1000"

# Set breaks from a substantive rule or a common reference distribution.
# Do not calculate separate breaks for each panel if colors must be comparable.
bounds = [0, 10, 20, 30, 40, 50]
cmap = plt.get_cmap("YlOrRd", len(bounds) - 1)
norm = BoundaryNorm(bounds, cmap.N, clip=False)

fig, axes = plt.subplots(
    1, len(panels),
    figsize=(12, 6),
    constrained_layout=True,
)

for ax, (title, gdf) in zip(axes, panels):
    gdf.plot(
        column=field,
        ax=ax,
        cmap=cmap,
        norm=norm,
        edgecolor="white",
        linewidth=0.25,
        missing_kwds={
            "color": "#d9d9d9",
            "edgecolor": "white",
            "label": "No data",
        },
    )
    ax.set_title(title)
    ax.set_axis_off()
    ax.set_aspect("equal")

sm = ScalarMappable(norm=norm, cmap=cmap)
sm.set_array([])
cbar = fig.colorbar(
    sm,
    ax=axes,
    boundaries=bounds,
    ticks=bounds,
    shrink=0.75,
    label="Rate per 1,000 people",
)

fig.suptitle("Comparison of rates across periods")
fig.savefig("comparison.png", dpi=300, bbox_inches="tight")
```

Use a shared `norm` and color map for panels that should be directly comparable. For discrete classes, label class intervals clearly, including whether endpoints are inclusive. Inspect how values exactly on breakpoints are assigned.

A single shared colorbar is often clearer than repeated legends. If panels use different variables, units, or scales, do not imply that colors are equivalent.

---

## Raster comparisons

Before comparing rasters, confirm:

- Same CRS, pixel size, grid alignment, and intended extent.
- Compatible units, dates, and data-processing methods.
- Correct handling of nodata, masks, and scale factors.
- Appropriate resampling: nearest-neighbor for categorical rasters; a suitable continuous method for continuous rasters.
- Whether the difference is calculated only where both rasters have valid observations.

Do not subtract rasters that merely share the same CRS if their cells are not aligned. Reprojecting and resampling can alter values; document the method. A raster difference should use a shared, valid-data mask and a diverging scale centered at zero when zero means no change.

---

## Basemaps and spatial context

Use a basemap only if it helps orient the reader or interpret the data. Basemap choices can introduce visual bias, obscure thematic colors, or imply precision and currency that are not justified.

When using `contextily` or web tiles:

- Reproject data to the tile CRS expected by the provider, commonly Web Mercator, only for display.
- Check provider terms, attribution, access availability, and tile usage limits.
- Do not rely on tile access in reproducible or offline workflows without a fallback.
- Keep the basemap visually subordinate to the thematic layer.
- Avoid using tiles as authoritative boundary or analytical data.

For sensitive, uncertain, or rapidly changing geographic contexts, a simple outline or no basemap may be more appropriate.

---

## Layout and communication

A finished comparison map should usually include:

- A title that states the subject, geography, and comparison period or groups.
- Panel titles that identify each time period or category.
- A legend with variable, units, class boundaries, and symbol meaning.
- A clear treatment of missing or suppressed data.
- Data source and relevant dates.
- A note describing normalization or change calculation when needed.
- A note about classification when class boundaries affect interpretation.
- Projection or scale information when it is important to the task.

Use a scale bar when geographic distance matters and the map design and projection support it. A north arrow is not automatically necessary; include it when orientation is not otherwise clear or when the audience requires it. Do not use an illustrative scale bar on a projection or layout where its length would be misleading.

Avoid misleading titles, unexplained abbreviations, tiny text, overlapping labels, and legends that require readers to infer the units.

---

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Mapping raw counts for areas with different populations | Large populations tend to have more events, confounding size and intensity | Use a defensible rate, density, or other measure when the question concerns relative frequency |
| Comparing panels with different class breaks | The same color can represent different values | Apply shared boundaries or clearly disclose separate scales |
| Independently applying natural breaks to each year | Apparent changes may be caused by changing bins | Use common thresholds or a pooled reference distribution for direct comparison |
| Treating a percentage as a percentage-point change | Misstates the magnitude of change between proportions | Subtract proportions and report the result in percentage points |
| Dividing by a zero or tiny baseline | Produces undefined or unstable percent changes | Define a baseline policy, flag unstable values, and consider absolute change |
| Joining on names or row order | Name variations and reordered rows create false matches | Join on validated stable identifiers and inspect unmatched rows |
| Assigning a CRS instead of transforming it | Coordinates are interpreted in the wrong location or units | Use `to_crs()` to transform; use `set_crs()` only when metadata establish the actual source CRS |
| Calculating area in geographic coordinates | Area measurements can be wrong or expressed in unsuitable units | Use an appropriate projected or equal-area CRS |
| Treating missing data as zero | Confuses unobserved values with actual zero values | Preserve missingness and use an explicit missing-data style |
| Comparing data after boundary changes without adjustment | Spatial-unit changes can create false trends | Reconcile units, aggregate to stable boundaries, or disclose the limitation |
| Using a diverging palette without a meaningful midpoint | Implies a meaningful center that may not exist | Use a sequential scale unless a substantive midpoint exists |
| Changing map extent or panel size between panels | Visual differences may come from layout rather than data | Use identical extents, projections, and panel dimensions |
| Clipping polygons at an arbitrary extent without disclosure | May imply incomplete areas or alter perceived shape | Use a consistent study boundary and explain the crop if needed |
| Overusing basemaps, labels, or boundary lines | Reduces thematic legibility | Reduce contrast, simplify context, or remove unnecessary layers |
| Assuming that visual differences establish statistical significance | Maps display observed or estimated values, not necessarily uncertainty | Include uncertainty or suppression information and avoid causal or significance claims without evidence |
| Silently repairing geometries | May change topology or geometry structure | Record repairs, inspect affected features, and retain provenance |

---

## Assumptions and limitations

- Comparisons are meaningful only when geographic units, definitions, measurements, and time coverage are sufficiently compatible.
- Normalization does not automatically remove bias. Rates may be unstable with small denominators, and denominators may not represent the population at risk.
- Aggregated maps can conceal variation within areas and can be sensitive to the chosen boundaries (the modifiable areal unit problem).
- A map’s color classes simplify continuous variation; they should not be treated as precise measurements.
- Estimates may have uncertainty, margins of error, or suppression rules. Include these where available and relevant.
- A visual association does not establish a causal relationship.
- Administrative boundaries and basemaps may be incomplete, outdated, generalized, or subject to licensing restrictions.

When these assumptions are not met, explain the limitation, change the analytical approach, or decline to claim a direct comparison.

---

## Verification checklist

### Data correctness

- [ ] Inputs and output records have the expected counts.
- [ ] Join keys are non-null and unique at the intended level.
- [ ] Unmatched and duplicate records have been inspected.
- [ ] Geometry CRS is known; all analytical operations use an appropriate CRS.
- [ ] Geometries and raster alignment have been checked.
- [ ] Variable units, dates, denominators, and missing-value conventions are documented.
- [ ] Derived values have been checked against hand-calculated examples.
- [ ] Zero, negative, and near-zero denominators are handled intentionally.
- [ ] Boundary or definition changes have been identified.

### Analytical correctness

- [ ] The mapped field answers the stated question.
- [ ] The comparison measure is labeled correctly as count, rate, percent change, or percentage-point change.
- [ ] Shared scales and class breaks are used where direct visual comparison is intended.
- [ ] The midpoint of any diverging scale has a substantive interpretation.
- [ ] Classification and missing-data choices are documented.
- [ ] Uncertainty, suppression, and limitations are represented or disclosed where relevant.

### Visual correctness

- [ ] Maps share extent, projection, size, and orientation when they are meant to be compared.
- [ ] Legends match the actual symbolization and show units and class limits.
- [ ] Colors remain distinguishable and have consistent meanings across panels.
- [ ] Missing data can be distinguished from zero or low values.
- [ ] Titles and panel labels identify the compared places, groups, and periods.
- [ ] No important features, labels, or legends are clipped or obscured.
- [ ] The map is legible at the intended display or print size.

### Export and reproducibility

- [ ] The exported file opens and renders as expected.
- [ ] Output resolution, dimensions, and format meet the delivery requirements.
- [ ] Data sources, key transformations, classification rules, and package versions are recorded as appropriate.
- [ ] The script can be rerun from documented inputs without relying on undocumented local state or unapproved network services.

---

## Expected outcome

A successful comparative map provides a fair visual basis for the intended comparison, makes its units and analytical choices understandable, and distinguishes actual spatial patterns from effects caused by classification, normalization, missing data, projection, or layout. It is reproducible, accessible to its intended audience, and accompanied by enough context to interpret its limitations responsibly.