# Python GIS Skill: Transportation Thematic Mapping

## Purpose

Create accurate, readable, and reproducible thematic maps of transportation systems and travel patterns using Python geospatial tools. Select methods that match the data and analytical question; preserve units, denominators, directionality, and spatial meaning; and verify both analytical results and map output.

Use this skill for maps involving roads, transit, bicycle and pedestrian networks, trips, traffic counts, crashes, service coverage, accessibility, travel times, or transportation-related demographic indicators.

## Core tools

Common Python libraries:

- **GeoPandas** for vector data, spatial joins, overlays, and mapping.
- **Shapely** for geometry operations.
- **pandas** and **NumPy** for tabular preparation and calculation.
- **Matplotlib** for map layout and styling.
- **pyproj** for coordinate reference systems.
- **contextily** for optional web basemaps.
- **mapclassify** for choropleth classification.
- **NetworkX**, **OSMnx**, or transportation-specific tools when network analysis is required.

Prefer explicit CRS, units, aggregation rules, and classification choices over defaults.

---

## 1. Begin with the mapping question

Before coding, identify:

1. **What is being mapped?**  
   Examples: annual crashes, peak-hour volume, transit frequency, trip flows, travel time to services.

2. **What does one record represent?**  
   A trip, road segment, intersection, stop, census area, route, or observation period?

3. **What is the intended comparison?**  
   Absolute burden, rate, concentration, change over time, network performance, or accessibility?

4. **What is the audience and geographic extent?**  
   A local street map may need street-level detail; a regional map may need aggregation or generalized geometry.

5. **What are the units and time period?**  
   Record these explicitly. Do not combine counts from incompatible periods or units without a documented conversion.

A map should communicate an analytical result, not merely display available fields.

---

## 2. Choose the right thematic method

### Choropleth maps

Use when the value describes an **area** or is a defensible area-level rate, such as:

- Crashes per resident or per vehicle-mile in a district.
- Transit trips per capita by neighborhood.
- Share of residents within a transit-access threshold.
- Average travel time summarized by zone.

Avoid mapping raw event counts as though they describe risk or intensity. Large or populous areas often have more events simply because they contain more people, roads, or exposure.

**Use rates or normalized measures** when comparison requires controlling for exposure, such as:

- Crashes per million vehicle-miles.
- Injuries per 10,000 residents.
- Transit boardings per service hour.
- Trips per household.
- Delay per vehicle-mile.

Always state the denominator and period. A rate can still be misleading if the denominator is incomplete, unstable, or not aligned with the numerator.

### Proportional or graduated symbols

Use when the value belongs to a **point** or when the geographic distribution of count totals matters. Scale symbol **area**, rather than radius, approximately with the data value. Set a minimum visible size and handle zero and missing values separately.

Examples: station boardings, intersection crashes, park-and-ride capacity.

### Network thematic maps

Use when the value belongs to a road, path, or transit segment:

- Style lines by volume, speed, delay, reliability, or service frequency.
- Use graduated line widths or color with a legible, bounded scale.
- Preserve segment direction where direction is analytically meaningful.
- Avoid implying that values apply to an entire route when they are measured only at selected locations.

### Flow and desire-line maps

Use for origin–destination movement. A straight line between zones communicates a relationship or desire line, **not the route actually traveled**. If depicting route assignment, use network paths and state the assignment or routing method.

Flow maps commonly need:

- A minimum-flow threshold, clearly reported.
- Width scaling that does not let a few large flows dominate.
- Transparency or aggregation for dense overlaps.
- Direction indicators when direction matters.
- Separate treatment of zero, suppressed, or unknown flows.

### Coverage and accessibility maps

Define “access” operationally. Examples include distance to a stop, service frequency within a walking network distance, or jobs reachable within a travel-time threshold.

Distinguish:

- **Euclidean distance** from **network distance**.
- Stop proximity from usable transit service.
- A threshold-based indicator from a continuous accessibility measure.
- Access in one direction or time period from all-day or all-purpose access.

---

## 3. Data preparation and validation

### Inspect before mapping

Check:

- Geometry type and geometry validity.
- CRS and coordinate units.
- Nulls, duplicates, and unexpected categories.
- Numeric fields, ranges, and units.
- Time period, direction, mode, and aggregation level.
- Whether identifiers uniquely identify the intended feature.

```python
import geopandas as gpd
import pandas as pd

gdf = gpd.read_file("input.gpkg")

print(gdf.shape)
print(gdf.crs)
print(gdf.geom_type.value_counts(dropna=False))
print(gdf.isna().sum())
print(gdf.dtypes)

if "value" in gdf:
    print(gdf["value"].describe())
```

### Validate geometry

Invalid geometries can cause spatial operations to fail or return unexpected results. Repair only when appropriate, and compare before and after. `make_valid` availability depends on the GeoPandas/Shapely version.

```python
invalid_count = (~gdf.geometry.is_valid).sum()
empty_count = gdf.geometry.is_empty.sum()
print("Invalid:", invalid_count, "Empty:", empty_count)

# Where supported, repair geometries and inspect the result.
# gdf["geometry"] = gdf.geometry.make_valid()
```

Do not silently discard features to make an operation succeed. Record any repair, filtering, or exclusion.

### Check duplicates and keys

A spatial or attribute join can multiply records. Before aggregation, confirm the intended key:

```python
print(gdf["segment_id"].isna().sum())
print(gdf["segment_id"].duplicated().sum())
```

If multiple records per feature are expected—such as observations by hour or direction—aggregate them deliberately and document the rule.

### Calculate rates carefully

```python
import numpy as np

# Example: events per 10,000 residents.
# A zero or missing denominator should not produce an invented rate.
gdf["rate_per_10k"] = np.where(
    gdf["population"].notna() & (gdf["population"] > 0),
    gdf["events"] / gdf["population"] * 10_000,
    np.nan,
)
```

Check that numerator and denominator refer to compatible places, periods, populations, and definitions. Small denominators can create unstable rates; consider aggregation, confidence intervals, or a clearly disclosed smoothing method rather than hiding volatility.

---

## 4. CRS, measurements, and spatial operations

### Choose CRS for the task

- Use a suitable **projected CRS** for local distances, buffers, lengths, and areas.
- Use an appropriate **equal-area projection** for area comparisons over broad regions.
- Use a suitable regional projection for regional maps and measurements.
- Use EPSG:4326 for data exchange or geographic coordinates, not for ordinary planar distance or area calculations.
- EPSG:3857 is often used for web tiles and display, but its area and distance distortion make it unsuitable for many measurements.

Inspect and set CRS only when it is known. `set_crs` assigns a CRS to existing coordinates; it does **not** transform them. Use `to_crs` to transform coordinates.

```python
# Assign only if the source coordinates are known to be in this CRS:
# gdf = gdf.set_crs("EPSG:4326")

# Transform coordinates to another CRS:
projected = gdf.to_crs("EPSG:26918")  # Example only; choose for the study area.
```

For a local study area, a starting point is:

```python
local_crs = gdf.estimate_utm_crs()
projected = gdf.to_crs(local_crs)
```

Do not automatically use UTM for large, multi-zone, polar, or otherwise unsuitable extents. Select a projection appropriate to the geography and measurement.

### Spatial joins and aggregation

Use spatial joins when assigning points to polygons or relating features by location. Check the join predicate, boundary behavior, and row counts.

```python
# GeoPandas uses predicate= in current versions.
joined = gpd.sjoin(
    points,
    zones[["zone_id", "geometry"]],
    how="left",
    predicate="within",
)
```

Points exactly on polygon boundaries may not be assigned by `within`; `intersects` may match multiple polygons. Decide how boundary cases should be handled and resolve duplicates according to the analytical design.

For repeated trips or observations, aggregate explicitly:

```python
zone_totals = (
    joined.groupby("zone_id", as_index=False)
          .agg(trips=("trip_id", "count"))
)
zones = zones.merge(zone_totals, on="zone_id", how="left")
zones["trips"] = zones["trips"].fillna(0)
```

Only fill missing results with zero when “no record” truly means zero. Missing, suppressed, and unobserved values are not automatically zero.

---

## 5. Classification and visual encoding

### Classification choices

Choose classification based on the analytical question and data distribution:

- **Equal interval:** comparable numeric ranges; can leave uneven class counts.
- **Quantiles:** similar feature counts per class; may make small differences appear prominent.
- **Natural breaks (Jenks):** groups clustered values; class limits are data-dependent.
- **Standard deviation:** useful when deviation from a meaningful mean is central.
- **Manual thresholds:** best when policy, engineering, or safety thresholds have meaning.

Do not select a classification solely because it produces an attractive map. Report class method and, when useful, break values. For maps intended for comparison across years or locations, keep thresholds fixed rather than recalculating them independently.

Handle outliers and skew explicitly. Consider a log scale for highly skewed positive values only when it is substantively appropriate and clearly explained. Do not transform zero or negative values without a valid method.

### Color and line design

- Use a **sequential** palette for ordered low-to-high values.
- Use a **diverging** palette when values have a meaningful midpoint, such as above/below target or positive/negative change.
- Use a **qualitative** palette for unordered categories.
- Use a colorblind-aware palette and ensure sufficient contrast.
- Reserve strong saturated colors for the most important layer.
- Make roads and boundaries visually subordinate to the thematic data unless they are the subject.
- For line networks, combine color and width only when the encodings remain readable; use a legend that explains both.

Do not imply precision beyond the source data. A map with finely graduated colors cannot compensate for sparse or uncertain observations.

---

## 6. Choropleth implementation pattern

This example assumes a polygon GeoDataFrame with a numeric field named `rate_per_10k`. Choose an appropriate projected CRS and classification method for the actual study.

```python
import matplotlib.pyplot as plt

plot_gdf = zones.to_crs(local_crs).copy()
value_col = "rate_per_10k"

# Missing values remain missing and receive their own style.
fig, ax = plt.subplots(figsize=(10, 8))

plot_gdf.plot(
    column=value_col,
    ax=ax,
    cmap="OrRd",
    scheme="Quantiles",  # Requires mapclassify.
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

ax.set_title("Transportation measure by area")
ax.set_axis_off()
fig.tight_layout()
fig.savefig("transportation_choropleth.png", dpi=300, bbox_inches="tight")
```

Before producing the final map:

- Confirm that the field is numeric and has expected units.
- Inspect the selected class breaks and class membership.
- Verify that missing values, zeros, and suppressed values are distinguishable where needed.
- Add a title, legend, time period, data source, and denominator or measure definition.
- Consider adding an inset or locator map for geographically broad or discontinuous areas.

If `mapclassify` is unavailable, install it or calculate documented class breaks explicitly. Avoid silently switching classification methods.

---

## 7. Transportation-specific analytical considerations

### Road and transit networks

- Network lines may be split inconsistently, overlap, or contain duplicate directions.
- Confirm whether edges are directed and whether attributes apply per direction.
- Aggregating bidirectional counts requires a documented rule; do not sum or average opposite directions blindly.
- Match observations to network segments using the study’s intended method. Nearest-edge matching can misassign points across parallel roads, stacked facilities, or divided highways.
- Validate network connectivity before shortest-path or service-area analysis.
- State whether routing uses walking, cycling, driving, or transit networks and identify restrictions, speeds, and time assumptions.

### Crashes and safety

- Distinguish crash count from crash rate and exposure-adjusted risk.
- Confirm location accuracy, severity definitions, reporting period, and duplicate handling.
- A point concentration map can be biased by geocoding and spatial density.
- Kernel density surfaces require a defensible bandwidth, cell size, and edge treatment; they display smoothed concentration, not causal risk.
- Do not imply that a high count alone means a location is more dangerous without exposure and context.

### Transit service

- Frequency depends on period, direction, service calendar, and whether scheduled or observed service is used.
- Headway and frequency are not interchangeable without a stated conversion; frequency is typically trips per unit time, while headway is time between trips.
- Stop buffers based on straight-line distance often overstate practical access where barriers or disconnected pedestrian networks exist.
- A stop location alone does not establish useful access; consider service span, frequency, transfer opportunities, and accessible paths when relevant.

### Trip flows

- Confirm the meaning of origin and destination zones, trip purpose, time window, and suppression rules.
- Aggregated desire lines can conceal within-zone movement and do not reveal exact routes.
- Consider aggregating small flows, grouping zones, or using an interactive/network representation when a static map becomes cluttered.
- Protect privacy and follow disclosure rules for sensitive origin–destination data.

---

## 8. Optional basemap use

A web basemap can aid orientation but introduces licensing, availability, and projection considerations. Use it only when it helps interpretation, keep it visually quiet, cite its provider, and do not treat it as authoritative transportation data.

When using `contextily`, map layers typically need to be displayed in Web Mercator (EPSG:3857). Reproject data for display, not for measurement:

```python
# Example pattern; requires contextily and a supported tile provider.
import contextily as ctx
import matplotlib.pyplot as plt

display_gdf = network.to_crs("EPSG:3857")

fig, ax = plt.subplots(figsize=(10, 8))
display_gdf.plot(ax=ax, color="#c23b22", linewidth=1.2)
ctx.add_basemap(ax, source=ctx.providers.CartoDB.Positron)
ax.set_axis_off()
fig.tight_layout()
```

Confirm tile-provider terms and attribution requirements. Do not add a basemap if it obscures the thematic layer or implies positional accuracy the source does not support.

---

## 9. Common errors and remedies

- **Measuring length or area in longitude/latitude:** reproject to a suitable projected CRS first.
- **Using `set_crs` as a transformation:** use `to_crs` to transform coordinates.
- **Assuming a spatial join is one-to-one:** inspect duplicate matches and row counts; decide boundary rules.
- **Replacing every missing value with zero:** distinguish true zero from missing, suppressed, or unobserved data.
- **Mapping raw totals as risk:** use an appropriate denominator or label the map as counts.
- **Using inconsistent time periods:** align observations, denominators, and service data before comparison.
- **Recomputing class breaks for every comparison map:** use fixed breaks for fair year-to-year or area-to-area comparison.
- **Treating straight desire lines as routes:** label them as flows or use a network assignment.
- **Using nearest-road matching without review:** inspect ambiguous matches and account for parallel or grade-separated roads.
- **Choosing a CRS by habit:** choose based on study area and analytical purpose.
- **Making every layer equally prominent:** establish a visual hierarchy.
- **Adding an unexplained smoothing or normalization step:** document the method and its effect.
- **Reporting excessive precision:** round to meaningful precision and match the source’s uncertainty.

---

## 10. Verification and quality assurance

Verify analysis and presentation separately.

### Analytical checks

- Confirm CRS and units before every distance, area, buffer, or length calculation.
- Compare feature counts and totals before and after joins, filters, and aggregation.
- Check for unexpected duplicate keys and unmatched features.
- Verify that rates recalculate correctly from their numerator and denominator.
- Inspect minimum, maximum, quantiles, zero counts, null counts, and outliers.
- Manually inspect a sample of spatial joins, network matches, or geocoded locations.
- Confirm flow totals reconcile with source totals, accounting for documented exclusions or suppression.
- For network analyses, inspect connectivity, directionality, and representative routes or service areas.
- Check that classification breaks, units, and labels agree.

### Visual checks

- Open the exported image at its intended display size.
- Confirm all areas and important network segments are visible and not clipped.
- Check legend readability, class order, units, and missing-data treatment.
- Verify color contrast, line visibility, and overlap.
- Ensure title and notes communicate the measure, geography, time period, source, and any normalization.
- Inspect at least one zoomed-in view and one whole-extent view for local and regional maps.

### Reproducibility

Record:

- Input datasets and versions or dates.
- CRS and any coordinate transformations.
- Filters, joins, and aggregation rules.
- Metric definitions, units, and denominators.
- Classification method and break values.
- Software/library versions when results may depend on them.
- Output path and figure dimensions.

Where practical, keep data preparation, analysis, and map rendering in separate steps so each can be checked independently.

---

## Expected outcome

A successful transportation thematic map:

- Answers a defined question with a measure suited to the data.
- Represents geography, direction, units, time, and missingness honestly.
- Uses appropriate spatial methods and a defensible CRS.
- Communicates patterns without implying unsupported risk, precision, or causality.
- Includes enough metadata for readers to interpret and reproduce the result.