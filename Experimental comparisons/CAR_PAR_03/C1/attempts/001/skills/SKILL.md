---
name: python-choropleth-mapping
description: Plan, implement, and validate choropleth maps in Python using polygon data and statistical attributes.
---

# Python GIS Choropleth Mapping

## Purpose

Create accurate, interpretable choropleth maps from polygon features and tabular or spatial data. A choropleth colors geographic areas according to a numeric value associated with each area. It is suited to showing comparable area-level values, such as rates, percentages, densities, or indices—not simply to decorating a map.

Use this skill when an agent needs to select an appropriate measure and classification, join data to polygons, create a static or interactive choropleth, or audit an existing map.

## Core principles

1. **Map a comparable measure.** Raw counts are usually not comparable across areas of different population or size. Prefer a well-defined rate, percentage, density, or index when that answers the question.
2. **Aggregate before calculating rates.** For combined areas or time periods, sum the numerator and denominator separately, then calculate the rate. Do not average area-level rates unless a weighted average is explicitly intended.
3. **Treat classification as a design decision.** Class breaks change the visual story. Choose them to fit the analytical question, state the method, and inspect the resulting ranges.
4. **Preserve missingness.** Missing, invalid, suppressed, and true-zero values are not interchangeable. Do not silently turn missing values into zero.
5. **Use an appropriate coordinate reference system (CRS).** Use a suitable projected CRS for area or distance calculations. Reproject to a display CRS only when needed for visualization.
6. **Make the map self-explanatory.** Include a title, units, time period, classification information, source, and a clear indication of missing data.

## When to use a choropleth

A choropleth is appropriate when:

- Each polygon has one numeric value, or one value can be derived for it.
- The values are meaningfully comparable across polygons.
- Polygon geography is relevant to the question.

Use another method, or accompany the choropleth with one, when the objective is to show event locations, within-area variation, uncertainty, or totals that primarily reflect area/population size. Consider proportional symbols, dot maps, hexbin maps, or small multiples. A choropleth summarizes each polygon and can conceal substantial variation within it.

## Key concepts and method selection

### Measures

- **Counts:** Use only when totals themselves are meaningful. They often emphasize large or populous areas.
- **Rates or percentages:** Use a relevant denominator and state the rate’s scale, such as “per 1,000 residents.”
- **Density:** Divide by area only when area-based concentration answers the question. Compute area in an appropriate projected CRS, not in longitude/latitude degrees.
- **Index or score:** Document its construction, direction, and reference period. Avoid implying it is a rate if it is not.

For a rate, verify that numerator and denominator use compatible populations, geographies, units, and time periods. A zero denominator is not a zero rate; represent the result as undefined or missing.

### Classification

Choose the classification method based on the purpose and distribution of the data:

| Method | Useful when | Cautions |
|---|---|---|
| Equal interval | Readers need fixed-width ranges; the scale has meaningful bounds | Skew and outliers can put most features in a few classes |
| Quantiles | A similar number of areas per class is useful for ranking | Values may be very similar across a class boundary; ties can make class sizes uneven |
| Natural breaks (Jenks) | Showing clusters in one observed distribution is useful | Breaks depend on the data; comparisons between maps or years can be misleading |
| Standard deviation | Values should be shown relative to the mean | Works best for distributions where mean and standard deviation are interpretable |
| Manual or policy thresholds | Thresholds have substantive meaning, such as legal or service categories | Explain the threshold source; classes may be very uneven |

Do not choose a method solely because it makes a map look more colorful. For comparisons between places or years, use consistent geography, units, and usually consistent breaks. If each map is classified independently, explain that colors represent relative positions within each map, not necessarily the same values.

### Color and visual hierarchy

- Use a **sequential** palette for ordered low-to-high values.
- Use a **diverging** palette when a meaningful midpoint separates two directions, such as below versus above a policy target.
- Use a **qualitative** palette only for categories, not ordered numeric values.
- Make the missing-data style distinct from the data palette.
- Check contrast, color-vision accessibility, label readability, and grayscale legibility where relevant.
- Avoid implying more precision than the data supports. Class counts and decimal places should be appropriate to the source data.

## Recommended workflow

### 1. Clarify the mapping question

Establish:

- The geography and its identifier.
- The measure, units, direction, and time period.
- Whether the map should show counts, rates, densities, or another measure.
- Whether comparisons across time or places must use fixed class breaks.
- The intended audience and output format.

If information is missing, state assumptions or ask for clarification rather than silently inventing definitions.

### 2. Inspect inputs

Check:

- Polygon validity, feature count, geometry type, and CRS.
- Attribute-table row count, key uniqueness, data types, and nulls.
- Identifier format and compatibility between datasets (for example, leading zeros, integer versus string, whitespace).
- Whether the table and polygons represent the same geography and period.
- Duplicate features, duplicate keys, and unexpected one-to-many relationships.

### 3. Prepare the measure

- Parse numeric fields explicitly.
- Compute rates only from compatible numerator and denominator fields.
- Keep zero, null, suppressed, and invalid values distinguishable when possible.
- Apply filters consistently and document them.
- For aggregation, aggregate counts or other additive quantities first, then derive the measure.

### 4. Join and validate

Join using a stable geographic key, not row order or display names when a reliable code exists. Check unmatched rows on both sides and investigate them. Choose a merge validation rule that matches the intended relationship.

### 5. Select CRS and classification

Use an appropriate projected CRS for area calculations. Choose classification and palette based on the distribution and comparison objective. Inspect class counts, ranges, and outliers before styling the map.

### 6. Render and annotate

Include enough context to interpret the map without relying on external explanation. Add a scale bar or north arrow only when they help; they do not replace a clear legend or CRS-aware analysis.

### 7. Verify and export

Run data checks, inspect the map visually, and confirm the exported file opens correctly. Save the script or parameters that reproduce the result.

## Implementation guidance

### Common Python tools

- **GeoPandas:** vector data I/O, joins, CRS transformations, and plotting.
- **Pandas / NumPy:** tabular cleaning, aggregation, and calculations.
- **Matplotlib:** static map layout, labels, legend styling, and export.
- **mapclassify:** classification schemes used by GeoPandas, including quantiles and natural breaks.
- **Shapely / PyProj:** geometry operations and CRS support, often used through GeoPandas.

Install packages in the project environment and record versions when reproducibility matters. GeoPandas classification schemes generally require `mapclassify`.

### Reusable static-map template

Adapt field names, paths, units, and classification parameters. This example assumes one polygon row per geographic key and a separate table with one row per key.

```python
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

POLYGONS_PATH = Path("areas.gpkg")
TABLE_PATH = Path("area_values.csv")
OUTPUT_PATH = Path("choropleth.png")

KEY = "area_id"
NUMERATOR = "events"
DENOMINATOR = "population"
VALUE = "rate_per_1000"

TITLE = "Event rate by area"
UNITS = "Events per 1,000 residents"
PERIOD = "2024"
CLASSIFICATION = "Quantiles"
N_CLASSES = 5

# Read inputs. Specify a layer= argument to read a named layer in a GeoPackage.
areas = gpd.read_file(POLYGONS_PATH)
table = pd.read_csv(TABLE_PATH, dtype={KEY: "string"})

# Normalize key representations without converting codes to numbers.
areas[KEY] = areas[KEY].astype("string").str.strip()
table[KEY] = table[KEY].astype("string").str.strip()

if areas.crs is None:
    raise ValueError("Polygon data has no CRS. Assign one only if its source CRS is known.")

if areas[KEY].isna().any():
    raise ValueError("Polygon data contains null geographic identifiers.")
if table[KEY].isna().any():
    raise ValueError("Attribute table contains null geographic identifiers.")
if areas[KEY].duplicated().any():
    raise ValueError("Polygon key is not unique; resolve or explain duplicate features.")
if table[KEY].duplicated().any():
    raise ValueError("Attribute-table key is not unique; aggregate or resolve duplicate rows.")

# Parse fields explicitly; invalid text becomes missing and must be investigated.
table[NUMERATOR] = pd.to_numeric(table[NUMERATOR], errors="coerce")
table[DENOMINATOR] = pd.to_numeric(table[DENOMINATOR], errors="coerce")

# A zero or missing denominator does not define a rate.
valid_denominator = table[DENOMINATOR].notna() & table[DENOMINATOR].gt(0)
table[VALUE] = pd.NA
table.loc[valid_denominator, VALUE] = (
    table.loc[valid_denominator, NUMERATOR]
    / table.loc[valid_denominator, DENOMINATOR]
    * 1000
)

table[VALUE] = pd.to_numeric(table[VALUE], errors="coerce")

# Validate the intended one-to-one relationship.
gdf = areas.merge(
    table[[KEY, VALUE]],
    on=KEY,
    how="left",
    validate="one_to_one",
    indicator=True,
)

# Report unmatched keys instead of silently treating them as zeros.
unmatched_polygons = gdf.loc[gdf["_merge"] == "left_only", KEY]
if not unmatched_polygons.empty:
    print(f"Polygon keys without table values: {len(unmatched_polygons)}")

table_keys_without_polygon = set(table[KEY]) - set(areas[KEY])
if table_keys_without_polygon:
    print(f"Table keys without polygons: {len(table_keys_without_polygon)}")

gdf = gdf.drop(columns="_merge")
gdf[VALUE] = pd.to_numeric(gdf[VALUE], errors="coerce")

valid_values = gdf[VALUE].dropna()
if valid_values.empty:
    raise ValueError("No valid values are available to map.")
if not valid_values.map(lambda x: pd.notna(x) and abs(x) != float("inf")).all():
    raise ValueError("Mapped values contain non-finite values.")

# Inspect the data before choosing or accepting class breaks.
print(valid_values.describe())
print(f"Mapped features: {valid_values.size}; missing features: {gdf[VALUE].isna().sum()}")

fig, ax = plt.subplots(figsize=(10, 8))

gdf.plot(
    column=VALUE,
    ax=ax,
    scheme=CLASSIFICATION,  # Requires mapclassify.
    k=N_CLASSES,
    cmap="YlOrRd",
    linewidth=0.25,
    edgecolor="white",
    legend=True,
    missing_kwds={
        "color": "#d9d9d9",
        "edgecolor": "white",
        "hatch": "///",
        "label": "No data",
    },
)

ax.set_title(f"{TITLE}\n{PERIOD}", loc="left", fontsize=15)
ax.set_axis_off()

# GeoPandas creates the legend; set its title when the legend is available.
if ax.get_legend() is not None:
    ax.get_legend().set_title(f"{UNITS}\n{CLASSIFICATION}, {N_CLASSES} classes")

fig.text(
    0.01,
    0.01,
    "Source: [insert source]. Rates use the stated denominator; missing values are not zero.",
    ha="left",
    fontsize=8,
)

fig.tight_layout()
fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight")
plt.close(fig)
```

### Notes on the template

- The code deliberately leaves undefined rates missing. Adapt the numerator and denominator logic to the actual data definition.
- If the join is one-to-many or many-to-one, aggregate or change `validate` only after confirming that relationship is intentional.
- Do not assign a CRS based on guesswork. `set_crs()` labels coordinates with a known CRS; `to_crs()` transforms coordinates from the existing CRS.
- If GeoPandas cannot find a supported classification scheme, install `mapclassify` in the active environment.
- Some library versions differ in legend and plotting behavior. Inspect the generated legend and pin or record package versions for repeatable production maps.
- For meaningful cross-map comparison, pass the same explicit classification breaks to every map rather than recalculating breaks independently.

### Calculating an area-based density

Calculate polygon area only after projecting to a suitable local projected or equal-area CRS. Select the CRS appropriate to the study region and units.

```python
# Replace with an appropriate projected CRS for the study region.
areas_projected = areas.to_crs("EPSG:XXXX")

areas_projected["area_km2"] = areas_projected.geometry.area / 1_000_000
```

Do not use an arbitrary projected CRS merely to obtain units. Verify its area properties and units. Web Mercator (EPSG:3857) is commonly used for web display, not for authoritative area calculations.

## Assumptions to state or verify

A reliable map depends on these assumptions being satisfied or documented:

- Polygon boundaries and tabular values refer to the same geographic units and vintage.
- Join identifiers uniquely and correctly identify those units.
- Numerators and denominators refer to compatible populations and time periods.
- Missing or suppressed values are not treated as zero.
- The selected measure and classification answer the intended question.
- The chosen CRS is appropriate for any spatial measurements performed.
- Polygon-level values are not interpreted as individual-level behavior. This is an ecological summary and may be affected by the modifiable areal unit problem (MAUP).

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Joining by row position | Feature and table order can differ | Join on a stable geographic key |
| Losing leading zeros in identifiers | Keys no longer match | Read codes as strings and normalize formatting |
| Duplicate join keys | Can duplicate or inflate features | Inspect, aggregate, or resolve duplicates before joining |
| Unmatched records ignored | Areas can appear blank or be omitted without explanation | Report unmatched keys on both sides and investigate |
| Mapping raw counts as comparable burden | Large or populous areas may dominate | Use a justified rate, density, or companion count map |
| Averaging rates without weights | Gives small and large denominators equal influence | Aggregate numerator and denominator, then recompute |
| Filling missing values with zero | Misrepresents unknown or suppressed values | Preserve missingness and symbolize it separately |
| Calculating area in geographic coordinates | Area units are not meaningful for this calculation | Reproject to a suitable projected CRS first |
| Setting rather than transforming a CRS | Coordinates are misinterpreted or misplaced | Use `set_crs` only for known source CRS; use `to_crs` to transform |
| Independently classifying maps meant for comparison | The same color may represent different values | Use common fixed breaks or clearly label relative classification |
| Too many classes or excessive decimal precision | Makes the map hard to read and implies false precision | Use a restrained number of classes and sensible labels |
| Legend omits units, period, or missing-data meaning | Readers cannot interpret colors correctly | Add units, time period, method, and a missing-data key |
| Relying on web tiles without reprojection | Layers may not align | Reproject the display layer appropriately and keep analysis CRS separate |
| Treating a polygon summary as individual-level evidence | Invites ecological fallacy | Describe results as area-level patterns |

## Verification checklist

### Data and join

- [ ] Polygon CRS is present and its meaning is known.
- [ ] Geographic identifiers have the expected format and no unintended nulls.
- [ ] Polygon and table key uniqueness matches the intended join.
- [ ] Join validation succeeds, or duplicate relationships have a documented explanation.
- [ ] Unmatched keys on both sides have been inspected.
- [ ] Feature count after joining is as expected; the join did not unexpectedly multiply polygons.

### Measure and classification

- [ ] Numeric fields parsed without unexplained coercions.
- [ ] Numerators and denominators are compatible and in the same intended units and period.
- [ ] Zero denominators, negative values, nulls, and outliers were examined.
- [ ] Rate or density calculations are correct and units are explicit.
- [ ] Classification method, number of classes, and resulting break values were inspected.
- [ ] Comparison maps use consistent breaks when direct comparison is intended.

### Visual and export

- [ ] Map extent, polygon placement, and visible gaps or overlaps are plausible.
- [ ] Colors have an intuitive direction and are distinguishable, including the missing-data style.
- [ ] Legend ranges, title, units, and missing-data label are readable and accurate.
- [ ] Title, time period, source, and relevant method notes are present.
- [ ] No unintended axes, clipping, or unreadable labels remain.
- [ ] Exported image or interactive artifact opens correctly at its intended size.

Where feasible, verify a few mapped values manually by tracing them from source rows through the calculation, join, class assignment, and legend. Save the data-processing script and map parameters so the result can be reproduced.

## Expected outcome

A correct choropleth should:

- Show the intended polygon geography with values joined to the correct areas.
- Represent comparable, clearly defined measures with units and period stated.
- Apply a defensible classification and palette.
- Distinguish missing data from zero and from low or high values.
- Include enough context for the audience to interpret the map.
- Be reproducible and supported by checks on the inputs, join, calculations, classes, and exported result.