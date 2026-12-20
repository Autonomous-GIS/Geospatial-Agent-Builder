# Python GIS Choropleth Mapping

## Purpose

Create accurate, readable, reproducible choropleth maps in Python. A choropleth assigns colors to geographic areas according to a numeric attribute. Use this skill to prepare spatial and tabular data, choose an appropriate mapped measure and classification, produce a map, and verify the result.

## When to use this skill

Use a choropleth when the value of interest is meaningfully associated with each mapped area, such as a rate, proportion, index, or area-level measurement.

Do **not** default to a choropleth for raw counts when geographic units differ substantially in population, area, or exposure. Consider mapping a rate or using a proportional-symbol map instead. Choropleths show values by area, not the distribution of individuals within that area.

## Core principles

1. **Choose the measure before choosing the colors.** Map the quantity the question asks about, not merely the easiest available column.
2. **Use comparable units.** A measure must have the same meaning and units across all mapped areas.
3. **Join by stable identifiers.** Never rely on row order or geographic names alone when a robust ID is available.
4. **Make classification and missing-data choices explicit.** Both affect the map’s interpretation.
5. **Do not imply more precision than the data support.** Avoid excessive classes, unjustified decimal places, or ambiguous legends.
6. **Keep the map reproducible.** Record data sources, transformations, CRS, classification method, class count or breaks, and software assumptions.
7. **Verify the map against the source data.** A visually plausible map can still contain incorrect joins or calculations.

## Common Python tools

- **GeoPandas**: read, inspect, join, and plot vector data.
- **pandas / NumPy**: clean tabular data and calculate measures.
- **Matplotlib**: titles, layout, legends, labels, and output files.
- **mapclassify**: commonly used classifications such as quantiles, equal interval, and natural breaks.
- **Shapely**: geometry inspection and repair.
- **pyproj**: CRS transformations, often accessed through GeoPandas.

Install the core packages as needed:

```bash
pip install geopandas matplotlib mapclassify
```

Optional basemap packages are not necessary for a valid choropleth. Add context only if it helps interpretation and does not obscure the thematic data.

## Recommended workflow

### 1. Clarify the mapping question

Establish:

- The geographic unit to map, such as counties, districts, or census tracts.
- The target measure and its unit.
- The time period and population or exposure denominator, if any.
- Whether zero, null, suppressed, and unavailable values have different meanings.
- The intended audience, output format, and level of detail.

For comparisons across time or places, confirm that definitions, boundaries, and data collection methods are sufficiently comparable.

### 2. Inspect the inputs

Read both the spatial file and the data table. Check:

- Row counts and column names.
- The intended geographic ID in each source.
- Whether IDs are unique at the intended map unit.
- Numeric types, units, nulls, zeros, and implausible values.
- Geometry type, CRS, and geometry validity.

Typical loading and inspection:

```python
import geopandas as gpd
import pandas as pd

areas = gpd.read_file("areas.gpkg")
data = pd.read_csv("measure.csv")

print(areas.shape, areas.columns.tolist(), areas.crs)
print(data.shape, data.columns.tolist())
print(areas.geom_type.value_counts(dropna=False))
```

IDs stored as strings may lose leading zeros if read as numbers. Preserve or restore them before joining. Normalize both sides consistently; do not remove meaningful characters or pad IDs without confirming the ID format.

### 3. Validate and perform the join

Prefer an authoritative, stable geographic ID. Normalize the key on both sides, check duplicates, then merge with an explicit join type and validation.

```python
key = "GEOID"

areas[key] = areas[key].astype("string").str.strip()
data[key] = data[key].astype("string").str.strip()

if areas[key].isna().any():
    raise ValueError("Spatial data contains missing geographic IDs.")
if data[key].isna().any():
    raise ValueError("Table contains missing geographic IDs.")
if areas[key].duplicated().any():
    raise ValueError("Spatial data has duplicate IDs; inspect the intended map unit.")
if data[key].duplicated().any():
    raise ValueError("Table has duplicate IDs; aggregate or resolve before joining.")

mapped = areas.merge(
    data,
    on=key,
    how="left",
    validate="one_to_one",
)
```

Use `validate="many_to_one"` or another appropriate relationship only when it matches the data model. If the data table has several rows per area, aggregate to the map unit first using a defensible method. Do not silently keep one duplicate row.

Check the join explicitly:

```python
print("Spatial areas:", len(areas))
print("Joined rows:", len(mapped))
print("Areas without a matched value:", mapped["measure"].isna().sum())
```

A left join preserves all geometries and makes unmatched areas visible as missing data. Use an inner join only when dropping unmatched areas is intentional and documented.

### 4. Calculate a defensible measure

For an event count and a compatible denominator, a rate may be calculated as:

```python
import numpy as np

denominator = mapped["population"]
numerator = mapped["events"]

valid_denominator = denominator.notna() & denominator.gt(0)
mapped["rate"] = np.nan
mapped.loc[valid_denominator, "rate"] = (
    numerator.loc[valid_denominator]
    / denominator.loc[valid_denominator]
    * 1000
)
```

Replace `1000` with the appropriate reporting scale. Confirm that numerator and denominator refer to compatible places, periods, populations, and definitions.

Rules for calculations:

- Keep zero values distinct from missing values.
- Do not divide by zero or by missing denominators.
- Do not convert suppressed or unavailable values to zero.
- Do not calculate an average of rates across areas when a pooled rate is required. For a pooled rate, aggregate compatible numerators and denominators first, then divide.
- Document any age adjustment, standardization, smoothing, or other transformation.
- If the data are estimates, preserve and communicate uncertainty where relevant.

### 5. Check geometry and coordinate reference system

A choropleth generally needs a usable polygon layer. Check for missing, empty, invalid, or unexpected geometries:

```python
print(mapped.geometry.isna().sum(), "missing geometries")
print(mapped.geometry.is_empty.sum(), "empty geometries")
print((~mapped.geometry.is_valid).sum(), "invalid geometries")
```

Repair geometries only when needed and preserve the original source. Prefer a validity-repair method supported by the installed Shapely version; inspect the result and confirm that the intended features remain. Avoid applying `buffer(0)` indiscriminately: it can alter geometry or conceal data problems.

A map can be drawn in a geographic CRS, but a suitable projected CRS is usually preferable for area-based analysis and many presentation maps. Choose a projection appropriate to the region. Do not calculate area, distance, or density in a geographic CRS unless the method explicitly accounts for it.

```python
if mapped.crs is None:
    raise ValueError("Spatial data has no CRS; establish its CRS before mapping.")

# Example only: select a projection appropriate to the study region.
# mapped = mapped.to_crs("EPSG:...")
```

Do not confuse assigning a CRS with transforming coordinates. `set_crs` declares what existing coordinates mean; `to_crs` transforms coordinates from a known CRS.

### 6. Choose a classification method

Classification converts a continuous measure into color intervals. The right choice depends on the data distribution and the purpose of the map.

| Method | Apply when | Main caution |
|---|---|---|
| **Quantiles** | The goal is to place roughly equal numbers of areas in each class, often for a single map. | Values close together may be separated; many tied values can produce uneven or collapsed classes. |
| **Equal interval** | The variable has a meaningful, understandable numeric range and equal-sized ranges aid interpretation. | Skewed data can leave classes empty or concentrate most areas in one class. |
| **Natural breaks (Jenks)** | The distribution has clusters and the goal is to group similar values within the mapped dataset. | Breaks are data-dependent and often unsuitable for direct comparison between maps. |
| **Fixed, policy, or scientific thresholds** | Established thresholds exist and the map must support a specific decision or interpretation. | Thresholds must be justified and consistently applied. |
| **Standard deviation** | The measure is suitable for interpreting deviations around a meaningful mean. | Often confusing for skewed data and values without a meaningful mean-based interpretation. |

Further guidance:

- Use a small, legible number of classes—often 4 to 7—unless the task requires another approach.
- For comparisons across regions or years, use the same breaks, color scale, units, and data definition. Independently recalculating quantiles can make maps look comparable when their values are not.
- For highly skewed data, inspect the distribution before choosing breaks. A transformation may be useful for analysis, but explain it and label the mapped values clearly.
- If the data have meaningful thresholds, prefer those over an arbitrary classification.
- Inspect class counts and break values. Ties can make quantile classes unequal or reduce the number of distinct classes.

Example using GeoPandas and `mapclassify`:

```python
import matplotlib.pyplot as plt

metric = "rate"
valid_values = mapped[metric].dropna()

if valid_values.empty:
    raise ValueError(f"No valid values in {metric!r}.")

fig, ax = plt.subplots(figsize=(10, 8))

mapped.plot(
    column=metric,
    ax=ax,
    cmap="YlOrRd",
    scheme="Quantiles",
    k=5,
    legend=True,
    edgecolor="white",
    linewidth=0.25,
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "No data",
    },
)

ax.set_title("Rate by area", loc="left")
ax.set_axis_off()
fig.tight_layout()
fig.savefig("choropleth.png", dpi=300, bbox_inches="tight")
plt.close(fig)
```

The `scheme` option requires `mapclassify`. If it is unavailable, install the dependency or classify values explicitly and construct a legend that matches the actual breaks. Do not label a map “quantiles” or “natural breaks” unless those methods were actually used.

### 7. Design the map

- Choose a **sequential** color ramp for ordered low-to-high values.
- Use a **diverging** ramp only when there is a meaningful midpoint, such as zero or a target threshold, and the data extend meaningfully on both sides.
- Use a **qualitative** palette for categories without numeric order, not for a continuous measure.
- Avoid rainbow palettes and palettes that are difficult to distinguish for common forms of color-vision deficiency.
- Make low and high values visually distinguishable without suggesting that a small numeric difference is necessarily important.
- Use unobtrusive polygon outlines. Excessive outline width can overpower small areas.
- Show missing values in a distinct neutral style and label them in the legend.
- Include a descriptive title and a legend with units. Add the time period, geographic level, data source, and relevant notes in a subtitle, caption, or accompanying metadata.
- Use a scale bar or north arrow only when useful and accurate. Do not add decorative map elements that do not help the reader.

A map should remain interpretable without relying on a basemap. If using one, use an appropriate CRS, check licensing and attribution requirements, and ensure the background does not compete with the thematic colors.

## Common errors and how to avoid them

- **Joining by row order:** Row order is not a geographic key. Join using validated IDs.
- **Mismatched IDs:** Check string formatting, leading zeros, whitespace, prefixes, and ID vintage on both sides.
- **Duplicate rows:** Aggregate or resolve duplicates before joining; do not conceal them with an arbitrary deduplication.
- **Wrong geographic vintage:** Ensure data IDs and polygon boundaries refer to compatible boundary definitions. A changed boundary may require a documented crosswalk or areal interpolation.
- **Mapping raw counts across unequal populations:** Prefer an appropriate rate or justify why a count is meaningful for the task.
- **Invalid rate calculations:** Check compatible numerators and denominators, zero denominators, units, and time periods.
- **Treating missing as zero:** Preserve missing, suppressed, and true-zero values as distinct states.
- **Using a misleading classification:** Inspect distributions, class breaks, and class counts; use consistent breaks for comparisons.
- **Mislabeling units or transformations:** State the scale factor, denominator, and any adjustment.
- **Ignoring CRS:** Confirm the CRS is defined and use suitable projections for spatial calculations.
- **Unexamined geometry repair:** Verify that repairs preserve expected features and geometry types.
- **Excessive detail:** Too many classes, labels, or decimal places reduce legibility without adding reliable information.
- **Hiding unmatched areas:** Check and report unmatched IDs; make no-data polygons visible where appropriate.

## Verification checklist

Before delivery, verify all of the following:

### Data and join

- [ ] The geographic ID and map unit are documented.
- [ ] The join key was normalized consistently and checked for duplicates.
- [ ] The join used a validation rule appropriate to the data relationship.
- [ ] The joined row count and unmatched-area count are understood.
- [ ] No geometry was dropped unintentionally.
- [ ] The data period, boundary vintage, and source definitions are compatible.

### Measure and classification

- [ ] The mapped variable answers the stated question.
- [ ] The measure’s units, denominator, scale factor, and transformations are correct.
- [ ] Nulls, zeros, suppressed values, and invalid denominators are handled distinctly.
- [ ] The distribution, minimum, maximum, and unusual values were reviewed.
- [ ] Classification method, class count or thresholds, and class counts were inspected.
- [ ] Breaks and colors are consistent when maps are intended for comparison.

### Spatial data and output

- [ ] CRS is defined and appropriate for the map and any spatial calculations.
- [ ] Geometry problems were checked and any repairs reviewed.
- [ ] The legend matches the mapped values, units, class breaks, and missing-data treatment.
- [ ] Titles and notes identify the measure, place, period, and source as needed.
- [ ] The saved image or file was opened and visually inspected for clipping, blank output, unreadable text, and unexpected missing areas.

Useful checks include:

```python
print(mapped["rate"].describe())
print(mapped[key].nunique(), "unique IDs")
print(mapped.geometry.geom_type.value_counts(dropna=False))
print(mapped.crs)
```

For a classed map, inspect the actual breaks and the number of features in each class. For a rate, manually recompute several records from the original numerator and denominator and compare them with the mapped value.

## Expected outcomes

A correct choropleth should:

- Represent the intended geographic units and measure.
- Preserve all areas required for the analysis, including those with no data where appropriate.
- Display an appropriate classification and an honest, interpretable legend.
- Use a suitable color scheme and clear supporting labels.
- Be reproducible from the recorded inputs, joins, calculations, CRS, and classification choices.
- Pass the data, spatial, and visual checks above.

## Assumptions and limitations

- Each mapped area has a valid geometry and can be matched to the intended attribute record.
- Area-level values are suitable for display at the selected geographic scale.
- Polygon color represents an area summary, not the distribution of values within that area.
- Results can be affected by boundary definitions and scale (the modifiable areal unit problem). Avoid interpreting area-level patterns as individual-level relationships.
- Classification changes visual emphasis; it does not change the underlying data.
- Small polygons may be difficult to see at the chosen output size. Consider an inset, a larger map, or a complementary table rather than distorting their geometry without disclosure.