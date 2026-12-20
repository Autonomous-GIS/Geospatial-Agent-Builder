# Python GIS Choropleth Mapping

## Purpose

Create accurate, reproducible, interpretable choropleth maps in Python. A choropleth colors geographic areas according to a value attached to each area. It is appropriate for comparing area-level measurements such as rates, proportions, counts, or index values—not for showing the precise location of individual events.

## When to use this skill

Use this workflow when asked to:

- Join tabular data to polygon boundaries and map a field.
- Calculate and map a rate, proportion, or other derived statistic by area.
- Choose or explain a classification method, color scale, legend, or map projection.
- Validate, improve, or export a choropleth.
- Diagnose misleading or broken polygon maps.

## Core principles

1. **Map the right statistic.** Raw counts often reflect population or area size. Use a rate, proportion, density, or another measure suited to the question when appropriate.
2. **Make geographic joins explicit.** Confirm that identifiers match, are unique where expected, and cover the intended geography.
3. **Choose classes deliberately.** Classification affects the visual story; state the method and number of classes.
4. **Treat missing values as missing.** Do not silently convert missing values to zero.
5. **Use an appropriate projection.** Geographic coordinates are suitable for many display tasks, but not for planar area or distance calculations.
6. **Design for interpretation.** Include units, time period, source, classification method, and a legible legend.
7. **Verify both data and map.** A polished rendering does not prove that the join, calculation, or classification is correct.

## Assumptions and inputs

A typical workflow uses:

- A polygon boundary dataset, loaded as a GeoPandas `GeoDataFrame`.
- A table of measurements, loaded as a pandas `DataFrame` or a `GeoDataFrame`.
- A shared geographic identifier, such as a district code or census-area ID.
- A numeric field to map, or inputs from which to calculate one.

Do not assume that names are unique or standardized, identifiers have the same type or formatting, polygon records are unique, or the data and boundaries refer to the same year or version.

## Recommended workflow

### 1. Inspect the data

Check geometry type, coordinate reference system (CRS), row counts, key fields, duplicates, nulls, and value ranges before mapping.

```python
import geopandas as gpd
import pandas as pd

areas = gpd.read_file("areas.geojson")
table = pd.read_csv("measurements.csv")

print(areas.shape, areas.crs)
print(areas.geometry.geom_type.value_counts(dropna=False))
print(areas["area_id"].head())
print(table.shape)
print(table[["area_id", "value"]].head())
print(table["area_id"].duplicated().sum())
print(table["value"].describe())
```

Resolve duplicate records according to the data’s meaning. Do not arbitrarily keep the first row. If multiple records represent valid components—such as counts by category—aggregate them using a justified rule before joining.

### 2. Normalize and validate join keys

Prefer stable geographic identifiers over names. Preserve meaningful leading zeros by treating identifiers as strings. Normalize both sides consistently, without removing meaningful characters.

```python
areas["area_id"] = areas["area_id"].astype("string").str.strip()
table["area_id"] = table["area_id"].astype("string").str.strip()

if table["area_id"].duplicated().any():
    raise ValueError("Measurement table has duplicate area_id values; resolve them before joining.")
```

Compare key coverage before mapping:

```python
area_keys = set(areas["area_id"].dropna())
table_keys = set(table["area_id"].dropna())

print("Polygons with no table match:", len(area_keys - table_keys))
print("Table keys with no polygon:", len(table_keys - area_keys))
```

Investigate mismatches. They can indicate different boundary vintages, inconsistent identifier formatting, incorrect geography, or missing records.

### 3. Join data to polygons

Use a left join from the polygon layer so that every area remains available for mapping. Use pandas’ `validate` option to detect unexpected join cardinality.

```python
map_gdf = areas.merge(
    table[["area_id", "value"]],
    on="area_id",
    how="left",
    validate="one_to_one",
    indicator=True,
)

print(map_gdf["_merge"].value_counts())
map_gdf = map_gdf.drop(columns="_merge")
```

Choose validation based on the intended relationship:

- `one_to_one`: one polygon per key and one table row per key.
- `many_to_one`: multiple polygon records may match a single summary row.
- `one_to_many` or `many_to_many`: usually a warning that the inputs need examination before mapping.

Do not replace unmatched values with zero unless zero is genuinely observed and scientifically meaningful.

### 4. Calculate an appropriate mapped measure

If the map is meant to compare frequency across areas with different populations or exposures, consider a rate or proportion instead of a raw count.

```python
import numpy as np

map_gdf["rate_per_1000"] = np.where(
    map_gdf["population"] > 0,
    map_gdf["events"] / map_gdf["population"] * 1000,
    np.nan,
)
```

Check denominators and units before calculating. A zero denominator should generally yield a missing or undefined rate, not zero. Do not sum rates to produce a regional rate; calculate the aggregate from summed numerators and denominators. For example:

```python
regional_rate = (
    map_gdf["events"].sum()
    / map_gdf["population"].sum()
    * 1000
)
```

For small counts or small populations, unsmoothed rates can be unstable. Consider whether uncertainty intervals, statistical smoothing, or a different unit of analysis are needed; explain any such method.

### 5. Select a projection

Inspect `map_gdf.crs`. Use a suitable projected CRS for measurements such as area, length, or distance. For visual display, choose a CRS appropriate to the region and purpose. Do not calculate planar area directly from longitude/latitude coordinates.

```python
if map_gdf.crs is None:
    raise ValueError("Input polygons have no CRS; establish the correct CRS before analysis.")

# Example only: select a suitable local projected CRS for the study region.
display_gdf = map_gdf.to_crs("EPSG:YOUR_APPROPRIATE_CRS")
```

Do not copy an example EPSG code without checking that it suits the area. For area calculations, project to a suitable equal-area CRS or use a geodesic method. Reprojecting changes coordinates, not the underlying geographic facts.

### 6. Inspect the distribution and select a classification

Look at the number of valid observations, range, skew, outliers, and any meaningful thresholds before choosing a classification.

```python
values = map_gdf["rate_per_1000"].dropna()

print("Valid:", len(values), "Missing:", map_gdf["rate_per_1000"].isna().sum())
print(values.describe())
print(values.quantile([0, 0.25, 0.5, 0.75, 1]))
```

Common approaches:

| Method | Useful when | Cautions |
|---|---|---|
| **Equal interval** | Values span a meaningful range and fixed-width intervals are interpretable. | Skew or outliers can put most areas in one class. |
| **Quantiles** | A similar number of areas in each class is useful for visual comparison. | Values can be very similar across a class boundary; ties can produce uneven classes. |
| **Natural breaks (Jenks)** | The distribution has clusters and the aim is to group similar values. | Classes depend on the dataset and are less suitable for direct comparisons across maps or time. |
| **Fixed policy or domain thresholds** | Established standards or meaningful thresholds exist. | Thresholds must be sourced and applied consistently. |
| **Standard deviation** | Relative distance from a meaningful mean is the intended message. | Often inappropriate for highly skewed or non-normal distributions. |

Use fewer classes when readability matters; five is a common starting point, not a rule. Use the same breaks when comparing time periods or regions if direct comparison is the goal. Recomputing quantiles independently can make colors represent different values on different maps.

`mapclassify` provides classification methods such as `Quantiles`, `EqualInterval`, and `NaturalBreaks`. It is an optional dependency; install it if using GeoPandas’ `scheme` plotting interface. Always inspect the resulting bins and actual class counts, especially with small datasets, ties, or repeated values.

### 7. Render the map

For a continuous measurement, use an ordered sequential color scale. For meaningful values centered on a reference point—such as zero change or a target—use a diverging scale with a clearly defined center. Avoid rainbow palettes for ordered quantities. Use a colorblind-aware palette where possible.

This pattern uses an explicit classification, colors missing data separately, and adds essential map context:

```python
import matplotlib.pyplot as plt
import mapclassify

column = "rate_per_1000"
valid = display_gdf[column].dropna()

if valid.empty:
    raise ValueError(f"No valid values to map in {column!r}.")

classifier = mapclassify.Quantiles(valid, k=5)
display_gdf["map_class"] = pd.Series(
    pd.NA, index=display_gdf.index, dtype="Int64"
)
display_gdf.loc[valid.index, "map_class"] = classifier.yb

fig, ax = plt.subplots(figsize=(10, 8))

display_gdf[display_gdf[column].notna()].plot(
    column="map_class",
    cmap="YlOrRd",
    categorical=True,
    legend=True,
    edgecolor="white",
    linewidth=0.25,
    ax=ax,
    legend_kwds={"title": "Rate class"},
)

display_gdf[display_gdf[column].isna()].plot(
    color="#d9d9d9",
    edgecolor="white",
    linewidth=0.25,
    ax=ax,
    label="No data",
)

ax.set_title("Rate by area, 2024")
ax.set_axis_off()
fig.text(
    0.01, 0.01,
    "Rate per 1,000 residents | Quantile classification, 5 classes | Source: …",
    ha="left",
    fontsize=8,
)
ax.legend(title="Data availability", loc="lower left")
fig.tight_layout()
fig.savefig("choropleth.png", dpi=300, bbox_inches="tight")
```

This example displays class codes in the legend unless custom labels are supplied. For a production map, use labels showing the actual numeric ranges and units, and identify the classification method. Verify that the displayed class breaks match `classifier.bins`; do not describe classes as equal-sized ranges when using quantiles or natural breaks.

An alternative is `GeoDataFrame.plot(column=..., scheme="Quantiles", k=5, legend=True)` when `mapclassify` is installed. Use it only after checking how the plotting library labels the legend and handles missing values.

### 8. Make the output interpretable

Include, as relevant:

- A descriptive title naming the measure and geography.
- The time period and units.
- A legend with readable class ranges and a separate no-data indicator.
- Data source and, if relevant, boundary source or vintage.
- Classification method and number of classes.
- A scale bar, north arrow, geographic labels, or inset only when they help interpretation.
- A note explaining whether rates are raw, adjusted, or smoothed.

Avoid overcrowding the map with basemaps or labels that compete with the thematic layer. For small or overlapping polygons, consider an inset, a different geographic level, or a complementary table/chart rather than obscuring the data.

## Implementation guidance and methods

### GeoPandas and Matplotlib

Use GeoPandas for reading, joining, reprojection, and polygon rendering. Use Matplotlib for layout, titles, legends, annotation, and export. This is a good default for static, reproducible maps.

Common useful methods:

- `gpd.read_file(...)`: read vector boundaries.
- `GeoDataFrame.merge(...)`: attach tabular data by a key.
- `GeoDataFrame.to_crs(...)`: reproject for analysis or display.
- `GeoDataFrame.plot(...)`: render polygons and thematic values.
- `GeoDataFrame.is_valid`, `.is_empty`, `.geom_type`: inspect geometries.

### Interactive maps

For interactive delivery, consider Folium or another web-mapping library. Use a stable color scale and fixed class breaks when comparisons matter. Check performance and privacy before publishing detailed geography or sensitive measures. Interactive maps still require the same validation, classification decisions, source notes, and accessible legend as static maps.

### Spatial joins

A spatial join (`geopandas.sjoin`) is appropriate when records have geometry and need to be assigned to polygons by location. It is not a replacement for an identifier-based join when trustworthy IDs already exist.

Before a spatial join, verify both CRSs match, understand the predicate (`within`, `intersects`, etc.), and inspect records that fall on boundaries or overlap multiple polygons. A point on a shared boundary may match more than one polygon under some predicates. Decide and document how such cases are handled.

## Assumptions to state or investigate

- Boundary and measurement data refer to compatible geographic units and time periods.
- The join key identifies the intended unit at the intended boundary vintage.
- Numeric values use consistent units and definitions across areas.
- Missing data are not equivalent to zero.
- The chosen statistic and classification suit the analytical question.
- A mapped area-level association is not evidence of an individual-level relationship. This is the ecological fallacy.
- Large polygons can dominate visual attention even when they represent few people. Consider a population-focused inset, cartogram, or supplementary chart if area size distorts interpretation.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Joining on names without checking spelling or uniqueness | Can create unmatched or incorrect records. | Prefer stable IDs; normalize keys and audit unmatched records. |
| Duplicate table keys | May multiply polygon rows or make the join ambiguous. | Aggregate or resolve records according to their meaning; validate merge cardinality. |
| Converting nulls to zero | Makes unavailable values look like measured zero. | Preserve nulls and render them distinctly. |
| Mapping raw counts across unequal populations | Confounds frequency with population size. | Calculate an appropriate rate, proportion, or density where justified. |
| Dividing by zero or using inconsistent denominators | Produces undefined or misleading values. | Check denominator, units, and numerator/denominator definitions. |
| Calculating area in a geographic CRS | Produces distorted planar measurements. | Reproject to a suitable equal-area or local projected CRS first. |
| Letting classification defaults choose the story | Can hide skew, outliers, or meaningful thresholds. | Inspect the distribution, choose and disclose a method, and verify breaks. |
| Comparing maps with independently calculated breaks | Identical colors may represent different values. | Fix shared class breaks and color limits for comparisons. |
| Treating an area-level pattern as an individual-level conclusion | Invites ecological fallacy. | Describe findings at the mapped geographic level. |
| Using a strong basemap or excessive outlines | Reduces thematic legibility. | Simplify the background and use unobtrusive boundaries. |
| Repairing invalid geometries without review | Can change or discard geometry. | Inspect invalid features and verify repaired outputs. |

## Validation and verification

Perform these checks before delivering a map.

### Data and join checks

- Confirm CRS is defined and geometry types are appropriate.
- Check that polygon keys are unique if one polygon per key is expected.
- Check table-key uniqueness or document the aggregation used.
- Compare polygon and table key sets and investigate unmatched keys.
- Confirm the post-join row count is plausible and that the join did not multiply polygons.
- Check null counts, zeros, negative values, ranges, and units for the mapped field.
- Recalculate a few sample rates by hand, including a zero-denominator case.
- Confirm that mapped values correspond to the intended time period and geography.

### Geometry checks

```python
print("Null geometries:", map_gdf.geometry.isna().sum())
print("Empty geometries:", map_gdf.geometry.is_empty.sum())
print("Invalid geometries:", (~map_gdf.geometry.is_valid).sum())
```

Do not apply `make_valid` or other repair operations blindly. If repair is necessary, record how many geometries changed and verify the result, including area or shape differences where relevant.

### Classification checks

- Confirm that every nonmissing value is assigned to exactly one class.
- Inspect class counts and bin edges.
- Check whether ties create empty or uneven classes.
- Confirm no values fall outside the intended range.
- Verify that colors progress in the intended order and missing values are visually distinct.
- For comparative maps, confirm all maps use the same breaks, units, and color mapping.

### Visual and output checks

- Render and inspect the final exported file, not only an interactive notebook preview.
- Confirm title, legend, units, source, time period, and no-data treatment are present.
- Check that small areas remain visible and no important region is unintentionally clipped.
- Verify text size, contrast, color accessibility, and resolution for the intended medium.
- Ensure the file opens and contains the expected map, projection, and extent.

## Expected outcomes

A successful workflow produces:

1. A validated polygon layer joined to the intended measurements.
2. A documented, appropriate statistic and classification.
3. A readable map in a suitable CRS with missing data represented honestly.
4. A reproducible artifact with clear units, time period, source, and legend.
5. Enough checks or notes for another analyst to assess and reproduce the result.

## Reporting template

When describing the result, state:

- **Measure and units:** What is mapped?
- **Geography and time period:** Which areas and dates are represented?
- **Data source and boundary vintage:** Where did the inputs come from?
- **Method:** How were joins, calculations, and classifications performed?
- **Missing data:** What does “no data” mean?
- **Interpretation caveat:** What should readers not infer from the map?

Example: “The map shows events per 1,000 residents by district in 2024. Counts were divided by the matching district population; districts with missing or zero population denominators are shown as no data. Colors use five quantile classes calculated for this year only, so class colors should not be compared directly with maps using different breaks.”