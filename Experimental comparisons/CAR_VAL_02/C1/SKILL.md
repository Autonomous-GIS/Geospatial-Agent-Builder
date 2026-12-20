# Choropleth Mapping with Python

## Purpose

Create accurate, interpretable, and reproducible choropleth maps from polygon geography and attribute data. A choropleth encodes a value assigned to each polygon using color. It is appropriate for showing how a comparable quantity varies across areas—not for showing raw counts when polygon sizes or populations differ substantially.

Use this skill when asked to join tabular data to geographic areas, select a classification method, create a static or interactive choropleth, or verify an existing choropleth workflow.

## Operating principles

1. **Understand what the mapped value means before choosing colors or classes.**
2. **Use comparable measures.** Prefer rates, proportions, or other appropriately normalized values when area populations or exposure differ.
3. **Match geographic identifiers carefully.** A successful join is not necessarily a correct join.
4. **Treat classification as an analytical choice.** Different methods can tell different visual stories.
5. **Make missing data and the legend explicit.**
6. **Validate the result against the source data and the map’s intended message.**
7. **Preserve reproducibility:** record the data sources, transformations, CRS, classification method, and map parameters.

---

## Core concepts

### Polygon and attribute data

A typical choropleth needs:

- A polygon dataset, such as GeoJSON, Shapefile, or GeoPackage.
- An attribute value for each polygon, either already in the geometry dataset or in a separate table.
- A geographic key that links the two sources, such as a census-area code.
- A clear definition of the mapped measure, its units, time period, and population or denominator where relevant.

A feature should represent the geographic unit being compared. Avoid mixing geographic levels or time periods unless the analysis explicitly accounts for them.

### Counts versus normalized values

Raw counts tend to be larger in places with more people, more businesses, or more land. Map a normalized measure when the goal is to compare prevalence or intensity.

Examples:

- Count: number of incidents
- Rate: incidents per 100,000 people
- Proportion: eligible people divided by total eligible population
- Density: events per square kilometer

A rate might be calculated as:

```python
gdf["rate_per_100k"] = (
    gdf["events"] / gdf["population"] * 100_000
)
```

Check the denominator before calculating. Zero or missing denominators should not silently become zero rates. Define how they will be handled, and document it.

Density based on polygon area requires an appropriate projected CRS. Measuring area in longitude/latitude coordinates is generally invalid for this purpose.

### Classification

Classification converts continuous values into a set of color classes. The method affects which areas appear similar or distinct.

Common methods:

- **Equal interval:** Divides the numeric range into equal-width classes. Use when absolute differences in units are meaningful and the range is not dominated by extreme values.
- **Quantiles:** Puts roughly the same number of features in each class. Use when a balanced visual distribution is important. Class values can span very different ranges, and tied values can prevent equal class counts.
- **Natural breaks (Jenks):** Finds groups based on gaps in the data. Useful for exploratory mapping of clustered distributions, but class boundaries are data-dependent and less suitable for direct comparisons across maps.
- **Standard deviation:** Shows distance from the mean in standard-deviation units. Use only when the distribution and interpretation of deviations support it.
- **Custom thresholds:** Use policy, scientific, or operational breakpoints when they have defensible meaning. Make threshold units and inclusivity clear.
- **Unclassified continuous scale:** Useful for preserving gradual variation, especially in interactive maps, but may make precise comparisons harder.

Choose the method based on the analytical question, not merely on which map looks most dramatic. For comparisons over time or between regions, use consistent class boundaries and color scales.

### Color and visual encoding

- Use a **sequential** palette for ordered values that rise from low to high.
- Use a **diverging** palette when values have a meaningful midpoint, such as zero or a policy target.
- Use a **qualitative** palette only for unordered categories, not continuous measurements.
- Make the direction of the scale clear: identify which end means lower and higher values.
- Use colors distinguishable in grayscale or for common color-vision deficiencies where practical.
- Avoid implying precision that the data does not support.
- Show missing or unobserved values with a distinct neutral color and a separate legend entry.

Do not treat a missing value as zero unless the data definition explicitly says that missing means zero.

---

## Recommended workflow

### 1. Clarify the mapping question

Before coding, determine:

- What geographic units should be mapped?
- What attribute and time period should be displayed?
- Is the value a count, rate, proportion, index, or category?
- What comparison should the viewer be able to make?
- Is the map intended for exploration, publication, or operational use?
- Should results be comparable with another map or time period?
- Is an interactive map required, or is a static map sufficient?

If essential information is missing, state assumptions or ask a focused clarification question.

### 2. Load and inspect the data

Use GeoPandas for vector data and pandas for tabular data.

```python
import geopandas as gpd
import pandas as pd

areas = gpd.read_file("areas.gpkg")
values = pd.read_csv("values.csv")

print(areas.shape, areas.crs)
print(areas.columns.tolist())
print(values.shape)
print(values.dtypes)
```

Inspect:

- Geometry type and validity
- Coordinate reference system (CRS)
- Key-column type and formatting
- Duplicate keys
- Missing values
- Numeric ranges and suspicious outliers
- Geographic coverage and time period

Do not assume a column is numeric just because it looks numeric. Values may contain commas, percent signs, suppression symbols, or text such as `"N/A"`.

### 3. Validate and prepare the join key

Normalize identifiers only in ways that preserve their meaning. Common problems include leading zeros, whitespace, different casing, numeric-versus-string types, and differing code formats.

```python
def normalize_key(series):
    return series.astype("string").str.strip()

areas["area_id"] = normalize_key(areas["area_id"])
values["area_id"] = normalize_key(values["area_id"])

if values["area_id"].duplicated().any():
    raise ValueError("The data table has duplicate area IDs; resolve them before joining.")

if areas["area_id"].duplicated().any():
    raise ValueError("The polygon layer has duplicate area IDs; inspect feature granularity.")
```

Do not convert identifiers to integers if leading zeros are meaningful. Do not remove punctuation or characters without confirming that they are formatting noise rather than part of the identifier.

### 4. Join attributes to polygons and check the result

Use a left join to retain all polygon features and expose unmatched features.

```python
gdf = areas.merge(
    values[["area_id", "value"]],
    on="area_id",
    how="left",
    validate="one_to_one",
    indicator=True,
)

print(gdf["_merge"].value_counts(dropna=False))
```

`validate="one_to_one"` is appropriate only if each polygon and each table row should have one matching key. Use a different validation mode only when the data model justifies it. Resolve one-to-many or many-to-many joins deliberately; do not accept duplicate polygons or duplicated records as a harmless side effect.

Check both directions:

- Which polygons have no matching row?
- Which table rows have no matching polygon?
- Did the row count change unexpectedly?
- Are unmatched records expected, such as areas outside the study region?

```python
unmatched_polygons = gdf.loc[gdf["_merge"] == "left_only", "area_id"]
unmatched_table = values.loc[
    ~values["area_id"].isin(areas["area_id"]), "area_id"
]
```

Remove the merge-status column after QA if it is not needed.

### 5. Prepare and validate the mapped value

Convert the mapped field deliberately and inspect conversion failures.

```python
gdf["value"] = pd.to_numeric(gdf["value"], errors="coerce")

print(gdf["value"].describe())
print("Missing:", gdf["value"].isna().sum())
print("Infinite:", (~gdf["value"].map(lambda x: pd.notna(x) and abs(x) != float("inf"))).sum())
```

A more direct finite-value check is:

```python
import numpy as np

finite_mask = np.isfinite(gdf["value"].to_numpy(dtype=float, na_value=np.nan))
```

Decide whether negative values are valid for the measure. Investigate impossible values, suppression codes, and unexpected unit scales before mapping. Do not silently clip, drop, or replace values to make the map look better.

If calculating a rate, retain the numerator and denominator for traceability. Handle invalid denominators explicitly:

```python
gdf["rate_per_100k"] = np.where(
    gdf["population"] > 0,
    gdf["events"] / gdf["population"] * 100_000,
    np.nan,
)
```

### 6. Check and set the CRS

Inspect the CRS before spatial operations, area calculations, or export.

- `set_crs(...)` assigns CRS metadata; it does **not** transform coordinates.
- `to_crs(...)` transforms coordinates from a known CRS to another CRS.

Never use `set_crs` to fix a layer whose coordinates are in the wrong projection. Confirm the source CRS from metadata or authoritative documentation.

For web maps, EPSG:4326 or EPSG:3857 may be needed depending on the library. For area, distance, and local measurement, use an appropriate projected CRS for the study region.

### 7. Select a classification method and boundaries

For a small number of features or values with meaningful thresholds, use explicit breaks. For an exploratory map, a library classifier can be useful.

Example with `mapclassify`:

```python
import mapclassify

values_for_classification = gdf.loc[
    gdf["value"].notna(), "value"
]

classifier = mapclassify.Quantiles(values_for_classification, k=5)
print(classifier.bins)
```

Common `mapclassify` options include `Quantiles`, `EqualInterval`, `NaturalBreaks`, and `UserDefined`. Install the package if needed, and check its documentation for the installed version.

Consider:

- Number of classes: often 4–7 is readable; more classes need a clear reason.
- Distribution: skew and outliers can dominate some methods.
- Repeated values: ties may lead to empty or uneven classes.
- Comparability: independently calculated breaks can make maps incomparable.
- Class boundary semantics: communicate whether boundaries are inclusive or exclusive if exact threshold interpretation matters.

Inspect a table of counts and ranges for each class before finalizing.

### 8. Create a static map

GeoPandas builds on Matplotlib and is suitable for static maps and reports.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(10, 8))

gdf.plot(
    column="value",
    ax=ax,
    cmap="Blues",
    scheme="Quantiles",       # Requires mapclassify
    k=5,
    legend=True,
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "No data",
    },
    edgecolor="white",
    linewidth=0.25,
)

ax.set_title("Measure by area")
ax.set_axis_off()
plt.tight_layout()
plt.savefig("choropleth.png", dpi=300, bbox_inches="tight")
```

Use `scheme` only when the desired classifier is supported and its output has been reviewed. For a diverging scale or custom boundaries, explicitly define the normalization and legend so that the midpoint and breaks are correct.

A static map should generally include:

- A descriptive title
- Units and time period
- A legible legend with class ranges
- A missing-data entry when applicable
- Geographic context as needed
- Source and relevant notes, such as rate denominator or classification method

Avoid clutter. Add scale bars or north arrows only when they help the reader interpret the map.

### 9. Create an interactive map when appropriate

Use an interactive map when the user needs pan/zoom, feature-level inspection, or popups. GeoPandas can export to GeoJSON; Folium is a common option.

```python
import folium
import branca

map_gdf = gdf.to_crs("EPSG:4326")

m = folium.Map(
    location=[map_gdf.geometry.centroid.y.mean(),
              map_gdf.geometry.centroid.x.mean()],
    zoom_start=6,
    tiles="CartoDB positron",
)

# Example: continuous color scale.
valid = map_gdf["value"].dropna()
color_scale = branca.colormap.linear.YlOrRd_09.scale(
    float(valid.min()),
    float(valid.max()),
)

def style_feature(feature):
    value = feature["properties"].get("value")
    if value is None:
        fill = "#d9d9d9"
    else:
        fill = color_scale(value)

    return {
        "fillColor": fill,
        "color": "#ffffff",
        "weight": 0.4,
        "fillOpacity": 0.75,
    }

folium.GeoJson(
    map_gdf,
    style_function=style_feature,
    tooltip=folium.GeoJsonTooltip(
        fields=["area_id", "value"],
        aliases=["Area:", "Value:"],
        localize=True,
    ),
).add_to(m)

color_scale.caption = "Value"
color_scale.add_to(m)
m.save("choropleth.html")
```

The example uses a continuous scale. If the map uses classes, apply the same explicit class boundaries in both the polygon styling and legend. Ensure missing values are handled separately rather than passed into the scale. For very large polygon datasets, simplify geometries carefully or use a tiled/vector-tile workflow to keep the map responsive.

### 10. Save data and document decisions

Keep a processed data product when useful, and retain source data unchanged.

```python
gdf.drop(columns=["_merge"], errors="ignore").to_file(
    "choropleth_data.gpkg",
    layer="areas",
    driver="GPKG",
)
```

Record at least:

- Source files and retrieval dates
- Geographic key and join behavior
- Measure definition, units, time period, numerator, and denominator
- Missing-data treatment
- CRS used for measurement and display
- Classification method, class count, and exact breaks
- Palette and legend interpretation
- Any geometry repair, filtering, or aggregation

---

## Method selection guide

| Situation | Recommended approach | Key caution |
|---|---|---|
| Comparing prevalence across areas with different populations | Rate or proportion, then sequential or diverging classification as appropriate | Verify denominator and uncertainty |
| Comparing absolute service burden | Raw counts may be appropriate | Label as counts; do not imply population-adjusted risk |
| Broad exploratory view of a skewed distribution | Quantiles or natural breaks; inspect resulting ranges | Outliers and ties can produce misleading classes |
| Need equal-width differences in original units | Equal interval | Extreme values can compress most features |
| Policy or scientific threshold interpretation | Custom thresholds | Cite the basis and define boundary rules |
| Comparing multiple years or regions | Fixed shared breaks and a consistent palette | Do not reclassify each map independently |
| Values centered on a meaningful target or zero | Diverging palette and midpoint-aware breaks | Ensure the midpoint has real interpretive meaning |
| Unknown, suppressed, or unreported values | Distinct missing-data style | Never imply that missing means zero |

---

## Assumptions and limits

A choropleth normally assumes that each polygon can be represented by the mapped value assigned to it. This can obscure variation inside large or heterogeneous areas. It is also affected by the **modifiable areal unit problem**: patterns may change when geographic boundaries or aggregation levels change.

Other limitations:

- Large polygons can dominate visual attention even when they contain few people.
- Color classes hide variation within each class.
- Rates based on small denominators can be unstable.
- Boundary changes over time can undermine comparisons.
- Geographic data may contain positional errors, invalid geometries, or mismatched vintages.
- A visually strong spatial pattern does not establish causation or statistical significance.

Consider a cartogram, dot-density map, proportional-symbol map, small-multiple display, or non-map chart when polygon area or internal variation would mislead the intended audience.

---

## Common errors and how to address them

### Join errors

**Symptoms:** unexpected missing polygons, duplicated features, inflated counts.

**Causes:** mismatched key formats, duplicate keys, wrong geographic level, many-to-many merge.

**Response:** inspect key samples and data types, verify uniqueness, compare unmatched keys in both directions, and use merge validation. Do not repair a join by dropping duplicates without understanding why they exist.

### Incorrect CRS handling

**Symptoms:** layers do not overlap, map appears in the wrong location, nonsensical area or distance.

**Causes:** missing or incorrect CRS metadata, confusing `set_crs` with `to_crs`.

**Response:** confirm source CRS, assign metadata only when known, then transform coordinates as needed.

### Mapping raw counts as if they were rates

**Symptoms:** high-population areas appear “worse” even when their per-person rate is lower.

**Response:** determine whether the question concerns burden or prevalence. Use a suitable denominator for comparative rates and label units clearly.

### Treating missing values as zero

**Symptoms:** unobserved areas appear to have the lowest value.

**Response:** preserve missingness, style it distinctly, and report its count and reason where known.

### Misleading classification

**Symptoms:** the map suggests sharp geographic breaks that are not meaningful, or maps across time cannot be compared.

**Response:** inspect class ranges and feature counts; use shared breaks for comparison; explain the method; test an alternative method as a sensitivity check.

### Misleading palette or legend

**Symptoms:** low/high direction is unclear, missing data looks like a valid class, or a diverging palette implies an unsupported midpoint.

**Response:** choose palette type based on measurement meaning; label the legend and missing values; verify colors against numeric values.

### Invalid geometries or slow rendering

**Symptoms:** plotting errors, missing polygons, or very large interactive output.

**Response:** inspect geometry validity and geometry types. Repair only when necessary, preserve the original, document the method, and compare the repaired geometry to the source. Simplify only when appropriate and maintain a suitable tolerance and CRS.

### Suppressed or specially coded data

**Symptoms:** strange extreme values or unexpected categories appear in a numeric map.

**Response:** consult source documentation. Convert suppression markers to missing values only when their meaning is understood; do not interpret codes as measurements.

---

## Verification checklist

Before delivering the map, confirm:

### Data and join
- [ ] The polygon and attribute datasets represent compatible geographies and time periods.
- [ ] Join keys are normalized without losing meaningful information.
- [ ] Duplicate keys are resolved or explicitly justified.
- [ ] Join cardinality was validated.
- [ ] Unmatched polygon and table records were inspected.
- [ ] Row and feature counts are consistent with expectations.

### Measurement
- [ ] The mapped quantity answers the stated question.
- [ ] Counts, rates, proportions, and units are not confused.
- [ ] Denominators and zero-denominator behavior are documented.
- [ ] Missing, suppressed, infinite, and invalid values are handled explicitly.
- [ ] Outliers and suspicious ranges were checked against source documentation.

### Spatial correctness
- [ ] CRS metadata is known and correct.
- [ ] CRS transformations use `to_crs`, not an incorrect reassignment.
- [ ] Layers align in a plotted inspection.
- [ ] Area or distance calculations use a suitable projected CRS.
- [ ] Geometry problems are documented and repaired only as needed.

### Cartographic correctness
- [ ] The classification method fits the analytical purpose.
- [ ] Class boundaries, class counts, and the number of features per class were inspected.
- [ ] Shared breaks are used when maps must be comparable.
- [ ] Palette type and direction match the data.
- [ ] Missing data has a distinct style and legend entry.
- [ ] Title, units, time period, and legend are clear.
- [ ] The map does not imply unsupported precision or causality.

### Output and reproducibility
- [ ] The file opens and renders at the intended size or in the intended viewer.
- [ ] The static image or interactive HTML was checked visually.
- [ ] Output data retains the intended CRS and relevant attributes.
- [ ] Sources, transformations, classification, and assumptions are recorded.

---

## Expected outcomes

A completed workflow should produce:

1. A polygon layer with a validated mapped attribute and documented join.
2. A choropleth whose colors and classes accurately represent the measure.
3. An explicit treatment of missing values.
4. A map that can be interpreted without guessing units or time period.
5. A reproducible record of data sources, CRS, transformations, classification, and caveats.
6. Evidence of QA, including join checks, value checks, and a visual inspection.

## Practical defaults

When requirements are unspecified:

- Use a sequential palette for nonnegative rates or quantities.
- Use a diverging palette only when a meaningful midpoint exists.
- Start with 5 classes for a static categorical legend, then verify that the ranges are interpretable.
- Use a quantile or natural-breaks classifier for exploration, not automatically for cross-map comparison.
- Preserve missing values and render them in neutral gray.
- Use a projected CRS for local measurement and EPSG:4326 for general web-map coordinate interchange.
- Include units, time period, data source, and classification method in the map or accompanying notes.
- State assumptions rather than silently choosing a denominator, threshold, or interpretation.