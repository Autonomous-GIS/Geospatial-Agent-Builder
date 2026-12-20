---
name: multivariate-thematic-mapping
description: Reusable guidance for preparing, classifying, mapping, and validating multivariate thematic maps with Python GIS tools.
---

# Python GIS: Multivariate Thematic Mapping

## Purpose

Create accurate, interpretable maps that show the geographic distribution of two or more variables without implying more than the data support. Prioritize sound data preparation, a suitable visual encoding, readable legends, and explicit validation.

Use this skill when a task involves choropleths, bivariate maps, proportional symbols, small multiples, or other thematic maps made with Python.

## Core principles

- **Map the intended quantity.** Distinguish counts from rates, proportions, densities, and index values.
- **Align data to geography deliberately.** Verify join keys, spatial relationships, aggregation rules, and coverage.
- **Choose classification for the question.** Classes can emphasize rank, magnitude, meaningful thresholds, or deviation from a reference.
- **Choose visual encodings with restraint.** A map that encodes too many variables at once is difficult to interpret.
- **Do not infer causation from spatial association.** A map describes patterns; it does not establish why they occur.
- **Make limitations visible.** Record missing data, suppressed values, uncertainty, denominator issues, and classification choices.

## Recommended Python tools

- **GeoPandas**: vector data, joins, projections, and plotting.
- **Pandas / NumPy**: data preparation, calculations, and validation.
- **Matplotlib**: map layout, legends, annotations, and export.
- **mapclassify**: common choropleth classification schemes.
- **contextily**: optional basemaps; use only when they add useful context.
- **Shapely / pyproj**: geometry operations and coordinate reference systems.

Check installed versions and function signatures when reusing code across environments.

## Workflow

### 1. Clarify the map’s purpose

Before coding, identify:

1. The geographic unit and intended audience.
2. Variables to show and what each variable measures.
3. Whether values are counts, rates, percentages, densities, or standardized indices.
4. The comparison being made: relative rank, absolute magnitude, change, or relationship between variables.
5. The intended output: exploratory map, report graphic, web map, or publication figure.
6. Any privacy, suppression, or uncertainty requirements.

If a variable’s definition, units, reference period, or denominator is unclear, resolve that before choosing a map design.

### 2. Load data and inspect it

```python
import geopandas as gpd
import pandas as pd
import numpy as np

areas = gpd.read_file("areas.gpkg")
table = pd.read_csv("indicators.csv")

print(areas.shape, areas.crs)
print(areas.dtypes)
print(areas.geometry.geom_type.value_counts(dropna=False))
print(table.shape)
print(table.dtypes)
```

Check:

- Expected number of features and records.
- Unique identifiers, nulls, duplicate records, and unexpected categories.
- Variable units, dates, and value ranges.
- Geometry types, empty geometries, and invalid geometries.
- Whether the data are already aggregated to the map’s geographic unit.

Do not treat a successful file read as evidence that the data are correct.

### 3. Prepare and validate joins

For an attribute join, confirm that the table has the intended key cardinality. A one-to-many join can silently duplicate polygons and distort counts or class frequencies.

```python
key = "area_id"

assert areas[key].notna().all()
assert table[key].notna().all()

duplicates = table.loc[table[key].duplicated(keep=False), key]
if not duplicates.empty:
    raise ValueError("Table key is not unique; aggregate or resolve duplicates first.")

mapped = areas.merge(table, on=key, how="left", validate="one_to_one")

print("Unmatched polygons:", mapped["indicator"].isna().sum())
print("Table keys absent from geography:",
      len(set(table[key]) - set(areas[key])))
```

Use the correct aggregation when the table has multiple records per area. For example, sum compatible counts, but do not generally sum rates or percentages. Recompute a combined rate from its numerator and denominator:

\[
\text{rate} = \frac{\sum \text{numerator}}{\sum \text{denominator}}
\]

If using a spatial join, choose the predicate intentionally (`within`, `intersects`, etc.). Points on polygon boundaries may match multiple polygons; resolve such cases explicitly. When aggregating points or smaller polygons into larger areas, document the assignment and aggregation rules.

### 4. Check coordinate reference systems and geometry

```python
if mapped.crs is None:
    raise ValueError("Input CRS is missing; establish the correct CRS before mapping.")

mapped = mapped.loc[
    mapped.geometry.notna() & ~mapped.geometry.is_empty
].copy()

invalid = ~mapped.geometry.is_valid
print("Invalid geometries:", int(invalid.sum()))
```

- Do not assign a CRS merely to silence an error. Use `set_crs` only when the existing coordinates’ CRS is known; use `to_crs` to transform coordinates.
- Use an appropriate projected CRS for area or distance calculations. Geographic coordinates in degrees are not suitable for most planar area calculations.
- Repair invalid geometries only when appropriate for the data and analysis. Record repairs and compare feature counts and extents before and after.
- Use a suitable equal-area projection when area-based normalization or area-weighted operations matter.

### 5. Calculate meaningful indicators

A choropleth of raw counts often reflects the size of the population or area rather than the phenomenon of interest. Consider a rate, percentage, density, or per-capita measure when appropriate.

```python
mapped["rate_per_1000"] = (
    mapped["event_count"] / mapped["population"] * 1000
)
```

Before calculating:

- Check for zero, negative, or missing denominators.
- Confirm numerator and denominator refer to compatible populations, geographies, and time periods.
- Use a documented suppression or small-denominator policy when estimates are unstable or privacy rules require it.
- Do not replace undefined rates with zero.
- Use area-weighted or population-weighted methods only when their assumptions fit the source data. A simple areal interpolation can be misleading when the phenomenon is not uniformly distributed within source zones.

### 6. Choose a multivariate map design

Select the simplest design that answers the question. More variables do not automatically make a map more informative.

| Method | Best used when | Main cautions |
|---|---|---|
| Separate small multiples | Comparing several variables or time periods using consistent geography | Use consistent scales and classification when comparison requires them. |
| Bivariate choropleth | Showing the joint pattern of exactly two variables on the same geographic units | Requires a carefully designed two-variable legend; class combinations can be hard to distinguish. |
| Choropleth plus proportional symbols | Showing an area-level rate or index plus a count or point-based quantity | Symbols can obscure polygons and overlap, especially in dense areas. |
| Dot density | Showing approximate distribution of counts within areas | Dots are usually simulated locations, not observed locations; explain the dot value and placement method. |
| Facets or separate thematic layers | Exploring several variables or communicating to a broad audience | Avoid making readers compare unrelated color scales without explanation. |
| PCA or other dimension reduction, followed by mapping | Summarizing many correlated variables for exploratory analysis | The component is a derived statistic; explain loadings, scaling, sign, and interpretation. It is not a direct measure of one original variable. |

For three or more unrelated variables, prefer small multiples or a small number of clearly justified derived measures over encoding every variable in one map.

### 7. Select an appropriate classification

Common choropleth schemes:

- **Quantiles**: similar numbers of features per class; useful for relative ranking. Values within classes can differ greatly, and ties can produce uneven classes.
- **Equal interval**: equal numeric ranges; useful when class widths need direct interpretation. Skewed data may leave classes empty or compress most features into one class.
- **Natural breaks (Jenks)**: groups values into internally similar classes; useful for displaying clusters in one distribution. Breaks are data-dependent and usually unsuitable for comparing independently classified maps.
- **Standard deviation**: shows deviation from a meaningful mean or reference; requires a distribution and a reference that make the standard-deviation interpretation appropriate.
- **Manual thresholds**: appropriate when policy, scientific, or operational cutoffs exist. Document the source of those thresholds.
- **Continuous scales**: appropriate when precise variation is more important than discrete class labels and the audience can interpret the scale.

Use the number of classes that remains legible and interpretable; five classes is a common starting point, not a rule. Inspect the distribution, class counts, and break values. Handle missing or suppressed data as a separate category rather than assigning them to the lowest class.

For time-series or side-by-side comparisons, use the same breaks across maps when the purpose is comparison. Recomputing quantiles separately can make maps look similar even when the underlying values have changed substantially.

Example using `mapclassify`:

```python
import mapclassify

variable = "rate_per_1000"
valid = mapped[variable].notna() & np.isfinite(mapped[variable])

values = mapped.loc[valid, variable].astype(float)
if values.nunique() < 5:
    raise ValueError("Fewer than five distinct values; reduce the number of classes.")

classifier = mapclassify.Quantiles(values.to_numpy(), k=5)
mapped["class_code"] = pd.Series(pd.NA, index=mapped.index, dtype="Int64")
mapped.loc[valid, "class_code"] = classifier.yb

print("Breaks:", classifier.bins)
print(mapped.loc[valid, "class_code"].value_counts().sort_index())
```

Repeated values can make the requested number of distinct quantile classes infeasible. Reduce the number of classes or use a suitable alternative; do not split equal values arbitrarily just to force equal class counts.

### 8. Choose color and symbol encodings

- **Sequential palette**: ordered values from low to high.
- **Diverging palette**: values meaningfully below and above a reference midpoint, such as zero or a policy target. Use a midpoint that has substantive meaning.
- **Qualitative palette**: unordered categories.
- **Bivariate palette**: a two-dimensional color matrix with both axes ordered. Provide a two-axis legend that makes the class combinations readable.

Check palettes for color-vision accessibility, sufficient contrast, and legibility in grayscale or small-size reproduction. Do not use a rainbow palette for ordered data. Reserve a distinct neutral style for missing or suppressed observations and explain it in the legend.

For proportional symbols, scale the **area**, not the radius, to the quantity. Reduce symbol opacity and outline symbols where useful; inspect overlap and consider inset maps, clustering, or a different design if dense points obscure the map.

### 9. Build the map and explain its encoding

Keep the title, units, geographic coverage, time period, source, and relevant definitions close to the map. Include a north arrow or scale bar only when it helps the reader. A basemap should provide context without competing with the thematic layer.

Basic GeoPandas plot:

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(10, 8))

mapped.plot(
    column="class_code",
    categorical=True,
    cmap="YlOrRd",
    linewidth=0.25,
    edgecolor="white",
    missing_kwds={
        "color": "#d9d9d9",
        "edgecolor": "white",
        "label": "No data",
    },
    legend=True,
    ax=ax,
)

ax.set_axis_off()
ax.set_title("Rate per 1,000 residents")
fig.tight_layout()
fig.savefig("thematic_map.png", dpi=300, bbox_inches="tight")
```

For report-quality maps, inspect and customize the legend labels so they show meaningful ranges and units rather than internal class codes. A bivariate map needs a two-axis legend, usually a matrix of colored swatches labelled with the low-to-high classes of both variables; a standard one-dimensional colorbar is insufficient.

When adding a web basemap with `contextily`, reproject the map to EPSG:3857 for display and ensure the basemap is visually subordinate. A basemap should not be mistaken for source data or used to imply spatial precision the thematic data do not have.

## Bivariate choropleth guidance

Use a bivariate choropleth when the audience needs to see the combined geographic pattern of two variables and can interpret a two-dimensional legend.

1. Confirm that both variables refer to the same geography, period, and target population.
2. Choose a defensible classification for each variable, often a small number of ordered classes.
3. Inspect ties, skew, outliers, and class counts independently for each variable.
4. Assign a color to every observed pair of classes.
5. Provide a bivariate legend with the axis labels, class order, and preferably numeric class ranges.
6. Include an explanation that colors represent combinations, not a third measured variable.

Quantile classes can help balance class membership but describe relative rank within the mapped dataset. For comparisons over time or across regions, use fixed thresholds or a shared classification if the purpose is to compare absolute values. Avoid presenting a complicated bivariate map when separate small multiples would be clearer.

## Common errors and remedies

- **Mapping counts as though they were rates**: calculate and map a suitable rate or clearly explain why counts are appropriate.
- **Duplicating polygons in a join**: validate key uniqueness and join cardinality; aggregate records before joining.
- **Treating a missing rate as zero**: preserve missing values and map them distinctly.
- **Using a wrong or missing CRS**: establish the source CRS before transforming or calculating distances and areas.
- **Summing percentages or rates**: recompute from compatible numerators and denominators.
- **Reclassifying each comparison independently**: use common breaks when cross-map comparison is intended.
- **Forcing a set number of quantile classes despite ties**: reduce class count or choose a different classification; keep tied values together.
- **Using a rainbow scale for ordered values**: use an appropriate sequential or diverging palette.
- **Using transparency as a substitute for a missing-data category**: encode missingness explicitly.
- **Showing too many variables in one panel**: use small multiples or simplify the question.
- **Ignoring small denominators, uncertainty, or suppression**: disclose limitations and follow applicable privacy and statistical guidance.
- **Interpreting neighboring colors as evidence of causation**: describe spatial patterns without making unsupported causal claims.

## Validation and expected outcomes

A correct result should have a documented preparation and mapping process, a readable map, and outputs that can be checked programmatically and visually.

### Programmatic checks

```python
assert mapped.geometry.notna().all()
assert not mapped.geometry.is_empty.any()
assert mapped["area_id"].is_unique
assert mapped.crs is not None

finite = mapped["rate_per_1000"].dropna().to_numpy()
assert np.isfinite(finite).all()
```

Also verify:

- Feature count before and after joins and geometry operations.
- Number of unmatched geography keys and extra table keys.
- No accidental duplicate rows or polygons.
- Denominators and calculated rates have plausible ranges.
- Class breaks, class membership, and class counts match the intended method.
- Every class pair in a bivariate map has a defined color and legend entry.
- Missing and suppressed values remain distinct from valid numeric classes.

### Visual checks

Render the final saved output and inspect it at its intended display size. Confirm:

- The geographic extent, orientation, and projection look reasonable.
- The legend communicates ranges, units, class order, and missing data.
- Colors and symbols are distinguishable and do not obscure geography.
- Small areas, dense point clusters, and boundary effects are handled acceptably.
- Titles, labels, source notes, and layout are legible.
- The map supports the intended comparison without suggesting unsupported precision or causation.

A plausible-looking map is not sufficient validation. Check the underlying records, calculations, classification, and rendering separately.