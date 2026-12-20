# Thematic Mapping of Counts with Python GIS

## Purpose

Use this skill to build, validate, and explain thematic maps of **event counts** in Python GIS workflows. Typical inputs include points representing incidents, visits, facilities, or observations; polygon boundaries used to aggregate those points; and tables containing counts already grouped by area.

A count map should answer a clear question: **where are the largest totals?** It should not be mistaken for a map of risk, density, probability, or rate unless the data and map explicitly represent those quantities.

## Core principles

### Counts are not rates

- A **count** is a total number of events in a place.
- A **rate** or **ratio** relates a count to a denominator, such as population, households, or person-time.
- A **density** relates a count to geographic area.

Map raw counts when total volume, workload, or service demand is the relevant quantity. Consider a rate or density when comparing places with substantially different populations, exposure, or sizes. Do not divide counts by area or population automatically: choose a denominator that matches the analytical question.

A large raw count can result from a large population, a large area, high underlying incidence, or some combination. A choropleth of raw counts does not separate these explanations.

### Polygon area can affect visual interpretation

A choropleth colors entire polygons. Large polygons dominate the visual field, and large areas may accumulate more events simply because they cover more space. If event location or spatial intensity is the focus, consider a point, grid, hexbin, or density map instead.

### Zero and missing are different

- **Zero** means the area was observed and no events were counted.
- **Missing / no data** means the value is unavailable, unassigned, suppressed, or otherwise unknown.

Never silently convert missing values to zero without confirming their meaning.

### Counts are usually nonnegative integers

Check that counts are nonnegative and integer-valued unless the mapped quantity is a weighted or estimated total. Weighted totals may be fractional; document that distinction.

## Choose a map method

| Method | Use when | Main caution |
|---|---|---|
| Polygon choropleth of raw counts | Total volume by reporting area is the intended message | Sensitive to polygon size and population |
| Graduated or proportional symbols at polygon centroids | Comparing totals while reducing emphasis on polygon area | Symbols can overlap; centroids may fall outside polygons |
| Dot-density map | Showing approximate distribution within areas | Dots are a visual representation, not individual event locations |
| Regular grid or hexbin counts | Comparing spatial concentration using uniform units | Results depend on grid size, origin, and boundary handling |
| Point map | Individual locations are meaningful and privacy permits | Overplotting can obscure concentrations; points may be sensitive |
| Rate or density choropleth | Comparing normalized intensity or exposure | Requires a suitable, reliable denominator; small denominators can produce unstable rates |

Use one main thematic method per map. A background boundary layer can add context, but avoid competing thematic layers that make the message unclear.

## Choose a classification method

Classification determines how numeric counts become visual classes. The same data can look very different under different schemes. Choose a method that serves the question, and record the breaks used.

- **Equal interval**: divides the numeric range into intervals of equal width. Useful when absolute differences are meaningful and values are not extremely skewed. A few large values can compress most areas into the lowest class.
- **Quantiles**: puts approximately the same number of areas in each class. Useful for showing relative rank. It can place very similar values in separate classes or separate very different values in the same class.
- **Natural breaks (Jenks)**: finds groupings in the observed values. Often useful for skewed data, but breaks are data-dependent and less suitable for comparing maps across time or regions unless the same breaks are reused.
- **Manually specified breaks**: best when policy thresholds, operational categories, or consistent cross-map comparisons matter. Explain the rationale for the thresholds.
- **Log-transformed classification**: can help with highly skewed counts. Make clear that classes were determined from a transformation; do not present transformed values as raw counts.
- **Standard-deviation classes**: generally not a first choice for highly skewed or zero-heavy counts because they rely on a distributional framing that may not fit the data.

For skewed data, inspect a histogram and summary statistics before choosing classes. Do not use a classification merely because it is a software default. If many areas are zero, ensure the map distinguishes zero from positive counts in a way that supports the intended interpretation.

## Recommended workflow

1. **Define the measure and geography**
   - State what constitutes one counted event.
   - Choose the reporting units and their identifiers.
   - Confirm whether the goal is total volume, relative rank, rate, density, or spatial concentration.

2. **Validate inputs**
   - Check geometry types, coordinate reference systems (CRS), identifiers, missing values, duplicates, and time periods.
   - Confirm that event records represent the intended population of events and that filters have been applied consistently.

3. **Assign events to reporting areas or join a prepared count table**
   - Choose and document the spatial predicate or join key.
   - Identify unmatched events and ambiguous boundary cases.

4. **Aggregate and preserve zero-count areas**
   - Count events by area, then attach the result to the full boundary dataset.
   - Keep zeros distinct from missing or suppressed values.

5. **Check the resulting counts**
   - Verify totals, uniqueness, ranges, and join completeness.
   - Investigate unexpected differences before mapping.

6. **Select a map form and classification**
   - Use a choropleth only when the polygon-level count is the message.
   - Select and document an appropriate classification and legend.

7. **Design, export, and verify**
   - Include a clear title, units, geographic context, data period, source, and readable legend.
   - Reopen the exported map or inspect the saved figure to confirm that it matches the intended output.

## Implementation guidance

### Libraries

Common Python tools include:

- `geopandas` for vector data and spatial joins
- `pandas` and `numpy` for tabular processing and checks
- `matplotlib` for static maps
- `mapclassify` for choropleth classification schemes

Install `mapclassify` if using GeoPandas classification schemes such as quantiles or natural breaks.

```bash
pip install geopandas matplotlib mapclassify
```

### Aggregate point events into polygons

The following example counts point features inside polygon features. It assumes that `polygons` contains a unique, non-null `zone_id` and that `points` contains one geometry per event.

```python
import geopandas as gpd

# Both layers must use the same CRS for a spatial join.
# Reproject one layer if needed; use a suitable local projected CRS
# for distance/area calculations, not necessarily for point-in-polygon.
if points.crs != polygons.crs:
    points = points.to_crs(polygons.crs)

if polygons["zone_id"].isna().any():
    raise ValueError("Polygon zone_id values must not be missing.")

if polygons["zone_id"].duplicated().any():
    raise ValueError("Polygon zone_id values must be unique.")

# 'within' assigns points strictly inside polygons.
joined = gpd.sjoin(
    points[["geometry"]],
    polygons[["zone_id", "geometry"]],
    how="left",
    predicate="within",
)

# A left join preserves events that did not match a polygon so they can be checked.
matched = joined.dropna(subset=["zone_id"])
counts = matched.groupby("zone_id").size()

# Start from all polygons so areas with no matched events receive an explicit zero.
result = polygons.copy()
result["count"] = (
    result["zone_id"]
    .map(counts)
    .fillna(0)
    .astype("int64")
)

unmatched_count = joined["zone_id"].isna().sum()
print(f"Unmatched events: {unmatched_count}")
print(result["count"].describe())
```

If an event has a weight or multiplicity, aggregate that field instead of counting rows:

```python
weighted_counts = (
    matched.groupby("zone_id")["event_weight"]
    .sum()
)
```

Validate weights before using them; weighted totals need not be integers.

### Boundary assignment policy

A point exactly on a polygon boundary may not match with `predicate="within"`. Other predicates, such as `intersects`, can match a boundary point to multiple adjacent polygons. Choose an explicit policy rather than allowing the spatial join to determine the analytical result accidentally.

Possible policies include:

- use `within` and report boundary/unmatched points;
- assign boundary points using an authoritative address or area identifier;
- apply a documented deterministic tie-break rule to multiple matches;
- use a source-specific convention for assigning points on shared boundaries.

Do not simply sum a spatial join using `intersects` if points can match multiple polygons; that can inflate counts. Inspect duplicates by event identifier after any join that can produce multiple matches.

### Join a prepared count table to polygons

When counts are already aggregated, prefer a key-based join over a spatial join. Check key types and uniqueness first.

```python
# counts_table should contain one row per zone_id.
if counts_table["zone_id"].duplicated().any():
    raise ValueError("Count table must have one row per zone_id.")

result = polygons.merge(
    counts_table[["zone_id", "count"]],
    on="zone_id",
    how="left",
    validate="one_to_one",
)
```

After the join, investigate missing counts. Fill them with zero only if the source and reporting rules establish that a missing row means zero events. Otherwise retain them as missing and style them as no data.

### Make a choropleth

This example uses quantiles. Quantiles are useful for relative ranking, but may not be appropriate for highly tied, zero-heavy, or strongly skewed counts. Confirm the resulting class breaks and class counts.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(10, 8))

result.plot(
    column="count",
    scheme="Quantiles",
    k=5,
    cmap="YlOrRd",
    linewidth=0.25,
    edgecolor="white",
    legend=True,
    legend_kwds={"title": "Events"},
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "No data",
    },
    ax=ax,
)

ax.set_title("Event counts by reporting area", loc="left")
ax.set_axis_off()
fig.tight_layout()
```

The `missing_kwds` style applies to missing values, not zeros. If zeros need a distinct visual category, build an explicit zero/nonzero classification or otherwise design the legend so the zero value is unmistakable.

For cross-year or cross-region comparisons, calculate a shared set of class breaks and use the same breaks on each map. Independently generated quantiles or natural breaks can make maps look comparable while representing different numeric ranges.

### Use transformed values carefully

For very skewed counts, a transformation such as `log1p(count)` may help reveal variation among smaller values while retaining zeros:

```python
import numpy as np

result["log_count"] = np.log1p(result["count"])
```

A map colored by `log_count` is a map classified or scaled on the transformed values. Label the map and legend accordingly, or provide raw-count break labels that accurately describe each class. Do not imply equal color steps correspond to equal differences in raw counts when they do not.

### Area and population denominators

Calculate density or rates only when they answer the question and the denominator is suitable. For example, area-based density requires area calculated in an appropriate projected CRS. A population rate requires a population denominator that matches the same geography and time period as the count.

Avoid dividing by polygon area simply to “correct” a count choropleth. Area density may not be relevant for events driven by population or exposure. Rates based on small denominators can be unstable; consider an appropriate statistical method, aggregation, or a count map alongside the rate map.

## Assumptions to state or check

A count map depends on assumptions that may not be visible in the figure:

- Each input record represents one event, or the weighting rule is documented.
- Events and boundary areas refer to compatible dates, definitions, and geographic coverage.
- Each event is assigned to at most one reporting area, unless multiple assignment is intentional.
- Polygon identifiers are stable and unique.
- Zero means “observed, with no events”; missing means something different.
- The selected classification and breaks are appropriate for the intended comparison.
- Any transformation, suppression, deduplication, filtering, or exclusion is documented.
- The map’s spatial units support the interpretation being made. Polygon patterns should not be treated as precise event locations.

## Common errors and remedies

| Error | Consequence | Remedy |
|---|---|---|
| Mapping raw counts as if they were risk | Large populations or areas may appear disproportionately affected | Use a relevant rate or denominator when the question is comparative risk or exposure |
| Treating missing values as zero | Understates counts or misrepresents unavailable areas | Confirm the data meaning; style no data separately |
| Joining layers in different CRSs | Failed or incorrect spatial assignments | Check CRS and reproject before spatial analysis |
| Using a geographic CRS for area or distance | Incorrect area/distance calculations | Reproject to a suitable projected CRS for the region and measurement |
| Using `intersects` without checking duplicate matches | Boundary events can be counted more than once | Apply a documented single-assignment policy and check event-level duplicates |
| Dropping unmatched events without investigation | Totals may not reconcile | Count, locate, and explain unmatched events |
| Mapping each year with independently calculated breaks | Apparent change may be caused by changing class breaks | Use shared, documented breaks for direct comparisons |
| Using too many classes | Hard-to-read legend and false precision | Use a small, defensible number of classes and inspect the result |
| Using quantiles with many tied values | Empty, uneven, or unintuitive classes | Inspect actual breaks; use fewer classes or meaningful manual breaks |
| Letting a few large values dominate an equal-interval map | Most areas appear nearly identical | Consider quantiles, natural breaks, transformations, or explicit thresholds |
| Filling missing join results with zero automatically | Unknown values become false zeros | Fill only when missing rows are known to mean zero |
| Using polygon size as a proxy for event concentration | Large areas attract visual attention without necessarily having higher intensity | Consider points, grids, symbols, or an appropriate rate/density |
| Using map colors without an informative legend | Readers cannot recover the represented count range | Label units, breaks, period, and no-data/zero categories clearly |

## Verification and quality assurance

Perform checks before and after rendering.

### Data and aggregation checks

```python
assert result["zone_id"].notna().all()
assert result["zone_id"].is_unique
assert result.geometry.notna().all()
assert (result["count"].dropna() >= 0).all()
```

For unweighted counts, confirm integer values and compare the mapped total with the intended event total:

```python
assert (result["count"] % 1 == 0).all()

mapped_total = result["count"].sum()
matched_total = len(matched)

print("Mapped total:", mapped_total)
print("Matched event rows:", matched_total)
```

These totals should agree when every matched row represents exactly one event, each event is assigned once, and the same filters were applied. If they do not, investigate duplicates, weights, exclusions, or unmatched records.

Additional checks:

- Confirm there is exactly one result row per reporting area.
- Check minimum, maximum, median, number of zeros, and number of missing values.
- Review unmatched and multiply matched event records.
- Compare a sample of aggregated areas with an independent manual or SQL calculation.
- Confirm totals before and after joins and filters.
- Inspect invalid or empty geometries and repair them only with an understood, documented method.
- Check the counts and actual numeric ranges within each classification class.

### Map checks

- Confirm the title describes **counts**, not rates or risk, unless that is what is mapped.
- Confirm the legend title and class labels state units and use accurate breaks.
- Confirm zero and no-data areas have distinguishable, intentional styles.
- Check that important high-count areas are not obscured by missing-value or outline styling.
- Verify the map extent, projection, scale, and contextual boundaries are appropriate.
- Inspect the exported file, not only the interactive or notebook preview.
- For comparisons, confirm all panels use the same geographic coverage, filters, units, and breaks.

## Expected outcome

A correct count map should:

- show the intended total number of events for each reporting area;
- retain areas with zero events and distinguish them from areas with unavailable data;
- avoid inflating counts through ambiguous or duplicated spatial assignments;
- use a classification and visual method suited to the analytical question;
- include enough information for a reader to interpret the counts, units, period, and breaks; and
- be reproducible from documented inputs, transformations, join rules, and mapping choices.