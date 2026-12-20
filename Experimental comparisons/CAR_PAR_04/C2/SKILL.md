# Python proportional-symbol mapping

Reusable guidance for Python GIS agents making defensible proportional-symbol maps from point or area-level quantitative data. Assumes GeoPandas/Matplotlib may be available, but adapt to the requested GIS library and installed versions. This is a cartographic implementation guide, not a substitute for checking data provenance, measurement validity, accessibility, or domain-specific analysis.

## Geographic reasoning determines the mark and location

**A proportional symbol describes a geographic quantity attached to a meaningful location or areal unit; the bubble is not the phenomenon.** First determine whether the user wants to compare total people/events, burden relative to population, facility magnitude, or actual event locations. A point symbol placed on a county centroid for a county-wide statistic locates the *reporting unit*, not the individuals or events. If spatial concentration, distribution within polygons, or population risk is the scientific target, a proportional circle at an arbitrary representative point can be misleading.

Make these choices before scaling symbols: (1) identify the observation unit, what was counted and reference period; (2) decide whether totals are commensurable and whether rate/denominator, origin–destination flow, or another representation better answers the question; (3) identify the true point location or, for aggregated units, select an explicit, qualified anchor (interior, geometric, population-weighted) with a stated reason; (4) check administrative boundaries, offshore/uninhabited centroids, positional uncertainty and whether several events/facilities legitimately coincide; (5) choose area-proportional encoding only if relative magnitude, not geographic footprint or distance, is the intended visual inference.

Treat apparent geographic concentrations cautiously: overlapping circles can hide small places, large-area counties can have small populations, and a circle at an area center cannot demonstrate a local hotspot. Distinguish zeros, unreported values and suppressed counts. **Record the geographic quantity, observation support, anchor meaning, location uncertainty, and the comparison that the circle sizes are permitted to express.**

## Decide whether proportional symbols fit

First establish the mapped question, observation unit/geography, attribute definition and units, time period, aggregation, and whether the value is a total, count, rate, ratio, index, or signed difference. Proportional symbols are most straightforward for nonnegative ratio-scale magnitudes such as totals/counts, shown as discrete points or as point symbols representing area-level data. They communicate magnitude at locations, not automatically density or a rate. Map rates/percentages with a choropleth when the intended comparison is the rate across areas; a bubble sized by a raw numerator answers a different question. For polygon data, either show a well-defined point per area over understated polygon context or choose a choropleth. Use graduated symbols if the user intentionally wants classes rather than exact unclassed ratios, and label the method honestly. Do not imply a linear size encoding supports arbitrary interval values or negative sign.

Before plotting, check there is a meaningful one-to-one relation between mapped feature and value. Confirm IDs are unique at the intended grain, joins have expected cardinality, aggregated values are not accidentally repeated, and unmatched features/null values are accounted for. Distinguish true zero, missing/unreported and excluded records. Resolve duplicate keys and aggregation choices rather than silently dropping or duplicating rows.

## Correct size mathematics

For proportional circles, **area**, not radius/diameter, tracks the quantity. If value is `v`, area is `A = k*v`; radius and diameter therefore scale as `sqrt(v)`. For two values 1 and 4, the areas must be in ratio 1:4 and diameters in ratio 1:2. The most common serious mistake is mapping value directly to a circle's diameter/radius, which makes area grow quadratically and exaggerates differences.

In `matplotlib.pyplot.scatter`, `s` is marker area in points squared (`pt²`), so for relative area-proportional bubbles use `s = area_factor * value`. `GeoDataFrame.plot(markersize=...)` is a convenient point-layer route, but inspect the installed GeoPandas/Matplotlib versions and confirm the semantics for that API. These are display-size symbols, not circles of ground area. Choose a transparent cap/anchor (e.g., largest bubble area in pt² for maximum data value); a hard cap is a visual design constraint, and values outside any chosen data range must not silently collapse to the same size. A zero has zero area and cannot be seen; add a separate zero marker or label if zero locations matter. Plot missing values separately or explicitly report them; never let nulls be silently interpreted as zero. Negative values cannot be passed as symbol area: select a method for signed values or encode absolute magnitude plus sign using a clearly explained second channel, only if appropriate.

Do not log-transform or otherwise compress values merely to make the map attractive: this abandons literal proportionality. If the spread makes the small bubbles invisible or the maximum overwhelms the map, diagnose the distribution and intended comparison. Consider another method, facets/inset, or a justified transformed/graded symbol treatment and disclose it. Perceptual compensation (e.g. Flannery) is not a default; it changes raw area ratios and should be used only with a defensible reason and a legend that reflects the actual treatment.

## Python implementation sketch

This minimal helper computes Matplotlib's `s` values for a finite, nonnegative numeric array. It deliberately rejects nulls, infinities and negatives; handle missing and signed observations explicitly before calling it. It is a relative display scale, not a geodesic area calculation.

```python
import math

def proportional_marker_areas(values, max_area_pt2=900.0):
    """Return Matplotlib scatter s values, area in pt² proportional to value."""
    if not math.isfinite(max_area_pt2) or max_area_pt2 <= 0:
        raise ValueError("max_area_pt2 must be finite and positive")
    vals = [float(v) for v in values]
    if any(not math.isfinite(v) for v in vals):
        raise ValueError("values must be finite; handle missing values first")
    if any(v < 0 for v in vals):
        raise ValueError("negative values need a separate sign treatment")
    vmax = max(vals, default=0.0)
    if vmax == 0:
        return [0.0 for _ in vals]
    return [max_area_pt2 * v / vmax for v in vals]
```

Example with points `gdf` and nonnegative numeric `count`: `sizes = proportional_marker_areas(gdf["count"], max_area_pt2=700)` then plot context first and draw points using `ax.scatter(gdf.geometry.x, gdf.geometry.y, s=sizes, ...)`. Ensure missing values have been treated before this call and points are in the same known CRS as context layers. `s` describes display area, so a projected CRS does not make these point markers ground-sized. For true geographic symbol footprints, use a GIS symbol system with actual-size semantics and a suitable projection; for actual ground area comparison, choose an appropriate equal-area projection for the region.

When joining tabular values, validate key types, uniqueness and cardinality (for example with pandas `merge(validate="one_to_one")` or the intended one-to-many relation). Check unmatched IDs explicitly. Use `set_crs` only to assign/repair CRS metadata when its truth is known; use `to_crs` to transform coordinates. For area observations, a centroid can fall outside a concave polygon; use a representative point that lies within the polygon where an internal point is needed, or use a different placement policy and explain it. For global or large extents, choose projection deliberately; for local display use an appropriate regional projected CRS and verify distortion. Matplotlib point symbols stay fixed in typographic display units regardless of CRS.

## Map communication and readability

Use one familiar symbol shape for the quantitative encoding. Keep color, transparency and other channels restrained; if color represents a second variable or positive/negative sign, state that explicitly and ensure it remains legible. Draw context/boundaries before bubbles. Draw smaller symbols above larger ones (e.g., sort largest-to-smallest before scatter if the rendering order leaves later points on top), but recognize coincident locations can still conceal records. Thin outlines can separate overlaps; edge linewidth also changes apparent/effective size, particularly for small symbols. Avoid arbitrary jitter that falsifies locations; if overlap cannot be solved faithfully, use an inset, separate panel, aggregation, interaction or another mapping approach.

Build a symbol-size legend from the same scale formula and symbol style as the map, with a few useful example values (such as low, middle and high) and clear units. A nested or stacked legend may be appropriate depending on room and comparison needs. Show zero distinctly from no data. State mapped measure, units, time frame, source, geography/aggregation, any scale transformation, and important caveats. Ensure legend circles are not visually mistaken for radius-proportional symbols; if map uses symbol classes, describe them as graduated rather than strictly proportional.

### Geographic falsification and interpretation checks

Inspect representative dense urban locations, sparse rural polygons, offshore or concave polygons, and coincident points when present. Ask whether the chosen anchor actually means something for the value; a circle at a county's geometric centroid may be far from the people counted. Compare mapped high/low symbols with original totals, any available population denominators and missing geographic coverage. Verify that dramatic clusters are not simply overlaps or reaggregation artifacts. If changing a defensible anchor or adding an inset changes the apparent geography, state that the visual location is a cartographic abstraction, not evidence of an event concentration.

## Verification before delivery

1. **Data:** inspect value type, range, units, null/zero/negative counts, unique feature IDs, duplicated join keys, records before/after joins, aggregation and exclusions. Compare a few mapped values with source records.
2. **Scale:** test known values (e.g. 1 and 4); check `s(4)/s(1)=4` and diameter ratio is `2`. Confirm monotonic size order, non-negative finite sizes, exact zero/missing behavior and no accidental clamping. Validate legend sample sizes using the same formula.
3. **Spatial:** check every layer's CRS is known; transform rather than relabel; assert layers align and inspect point placement. Confirm polygon label/symbol points lie where intended.
4. **Visual:** render at intended final output dimensions and inspect it. Look for hidden bubbles, illegible small marks, overdominant maximum symbols, edge inflation, clipping, shifted layers, color contrast and legend mismatch. Correct mathematical scaling does not guarantee a readable map.
5. **Artifact:** save with explicit format, figure size and resolution suitable for the use; reopen/render the exported file to catch layout, font, cropping and transparency issues. Include a concise statement of method and known limitations.

## Common failures and expected outcomes

- **Using diameter proportional to data:** exaggerates high values; correct by using area proportionality and verify known ratios.
- **Plotting rates as raw counts:** communicates a different quantity; choose rate-appropriate choropleth or explicitly explain the mapped denominator/measure.
- **Null/zero conflation, negative sizes, bad joins or silent duplication:** map becomes incomplete or false; validate and make exclusions visible.
- **`set_crs` mistaken for coordinate transformation, or unknown CRS treated as known:** layers shift; establish CRS provenance and transform using `to_crs`.
- **Bubble occlusion and poor legend:** values become unreadable despite correct scaling; inspect final render, draw smaller symbols last, revise legend or method.
- **Unexplained nonlinear scaling/size caps:** comparisons are misrepresented; report the transformation and scale limits or avoid them.

A successful result preserves intended value comparisons, makes units and missingness clear, aligns spatial layers, provides a scale-matched legend, and remains interpretable in its exported form. State assumptions and unresolved data/visual limitations rather than overclaiming.

## Source and validation note

The associated recorded decision rules connect method, area scaling, Python sizing/CRS behavior, and legend/overlap choices to reviewed cartographic instruction and official API documentation. GeoPandas references consulted include a versioned 0.11 API page and a development snapshot of current docs; Matplotlib stable documentation was 3.11.x during this build. Re-check APIs against the installed software. The formula and helper are self-authored; no independently supplied evaluation cases or user-observed map outcomes have been provided.

## Decision rules and supporting evidence

### select-mark-method

When: When selecting a thematic encoding for a single quantitative observation per location or area.

Action: Identify the real geographic observation and comparison first: event/facility location versus value aggregated to an areal unit, total magnitude versus at-risk-population rate, and whether the symbol anchor will imply a false physical site. Use proportional symbols for defensible nonnegative magnitudes, select a documented anchor for aggregate areas, and prefer another representation when the geographic question concerns within-area patterns, exposure or areal rates. Prefer graduated symbols only when class comparison is intentionally more important than exact ratios. Check that the measure, unit, aggregation level, geography, and one-record-per-feature relationship are coherent before mapping.

Limits: A rate/percentage should not be shown as a total-sized bubble without explicit intent; rates generally suit choropleths. Proportional symbol size cannot inherently communicate sign. Do not use symbol size to imply density unless the mapped quantity and denominator support that interpretation. Avoid classing while describing the map as exactly proportional.

Check: Audit the attribute definition and units, row/feature key cardinality, aggregation and missingness; compare the stated map purpose with the chosen variable and mark. Confirm joins have no unexpected duplicate keys or dropped features.

Sources: [Proportional symbols—ArcGIS Pro | Documentation](https://pro.arcgis.com/en/pro-app/3.0/help/mapping/layer-properties/proportional-symbology.htm), [Untitled](https://people.brandonu.ca/wiseman/files/Topic-9-Proportional-Symbol-Mapping-3.pdf)

### scale-area-not-diameter

When: When converting nonnegative quantitative magnitudes into circular or other similar proportional symbols in a static Matplotlib/GeoPandas plot.

Action: Make symbol area proportional to value. For circles, radius/diameter is proportional to the square root of value. In Matplotlib scatter use `s = area_factor * value` (points squared) rather than passing a radius-like value directly; for APIs that accept a linear diameter use `diameter = diameter_factor * sqrt(value)`. Choose a transparent scale anchor, `area_factor = max_area_points2 / max_value`, and use one consistent factor for all features and legend symbols.

Limits: This is relative scaling of a nonnegative ratio-scale quantity, not a conversion to ground dimensions. Exclude or specially encode missing values; zero has zero area and may need a distinct zero marker/annotation. Do not apply to negative values as raw sizes; encode sign separately or use another method. Using fixed maximum area is a deliberate capped visual scale, not the same as unbounded absolute symbol dimensions. Any nonlinear compensation (e.g. Flannery) changes literal area ratios and must be disclosed, justified, and kept consistent with legend.

Check: For test values such as 1 and 4, confirm calculated marker areas have ratio 1:4 while diameters have ratio 1:2. Check nonnegativity, finiteness, monotonic ordering, zero/missing handling, and that the actual/legend marker sizing uses the same scale.

Sources: [Untitled](https://people.brandonu.ca/wiseman/files/Topic-9-Proportional-Symbol-Mapping-3.pdf), [Untitled](https://people.brandonu.ca/wiseman/files/Topic-9-Proportional-Symbol-Mapping-3.pdf), [Matplotlib 3.11.1 documentation](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.scatter.html)

### spatial-join-render-verify

When: When assembling a Python GIS proportional-symbol map from spatial features and attributes, especially after joins or combining layers.

Action: Validate geometry types, unique geography key, join cardinality and value missingness before plotting. Ensure every layer has known CRS; use `to_crs()` to transform coordinates to a common map CRS (never use `set_crs()` as a transformation). For polygon observations, choose a representative point that lies within each polygon rather than blindly using centroid where it may fall outside, unless centroid placement is intended. GeoPandas `plot(markersize=...)` applies to point geometries; for precise size and legend control use Matplotlib `scatter(x,y,s=...)` in a projected display coordinate system. Draw base/context layers first and bubbles afterward; control clipping, marker edge width, transparency and draw order. Inspect installed API/version; export then reopen/check the final artifact.

Limits: Matplotlib scatter `s` is a display area in points squared, not a ground area or map coordinate; setting a projected CRS does not turn those screen markers into real-world circles. If the objective is actual geographic footprint, use a suitable projection and a GIS symbol system with ground-size semantics, not scatter. No universal projection fits all extents; select for the region and use equal-area when comparing actual ground areas. Avoid marker overlap masking small features; use transparency, outlines, offsets/insets, aggregation or interaction only if they preserve positional meaning and disclose alterations.

Check: Assert CRS is defined and equivalent after transformation; compare matched IDs/row counts before and after join and document unmatched/null records. Check sample point-in-polygon semantics when representing polygons. Confirm scatter area vector equals the intended size scale. Inspect PNG/PDF at target output dimensions for shifted layers, clipping, occlusion, border inflation and readable legend.

Sources: [GeoPandas 0.11.0+0.g1977b50.dirty documentation](https://geopandas.org/en/v0.11.0/docs/reference/api/geopandas.GeoDataFrame.plot.html), [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Matplotlib 3.11.1 documentation](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.scatter.html)

### legend-overlap-communication

When: When designing the map's legend and final symbol appearance, especially with a wide value range, zeros, nulls, or dense locations.

Action: Include a size legend with a few labeled representative values and the unit; construct circles using the same scaling function as the map. Label the mapped quantity, population/time frame, source, aggregation/geography and any missing or excluded values. Explicitly distinguish zero from unavailable; zero may be invisible at its mathematically correct size. Limit extra visual channels, using color sparingly for a separate meaningful variable or sign. Order drawing so smaller marks remain visible, use restrained transparency/outline, and if overlap prevents comparison consider an inset, aggregation, interaction or a different method while avoiding deceptive displacement. Review at intended display/print scale; a mathematically correct proportional map may still be unreadable.

Limits: Graduated/range-graded circles improve readability in some cases but break exact proportionality and must be described as classed. Perceptual compensation (including Flannery) alters raw area ratios; not a default, and if used disclose method and make legend consistent. Do not solve overlap by obscuring the mapped measurement, selectively dropping observations, or presenting false position. No universal number of legend values or symbol diameter is assumed.

Check: Numerically compare each legend marker's s/area to the same scale formula as map symbols; render legend and map together. Inspect dense clusters and largest/smallest symbols at final output size, distinguish zero/null visually and in labels, and ensure no missing/overlapping marks invalidate comparisons.

Sources: [Untitled](https://people.brandonu.ca/wiseman/files/Topic-9-Proportional-Symbol-Mapping-3.pdf), [Proportional symbols—ArcGIS Pro | Documentation](https://pro.arcgis.com/en/pro-app/3.0/help/mapping/layer-properties/proportional-symbology.htm)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable checks are self-authored arithmetic/boundary cases only; no independently supplied references, external cartographer review, or blinded task evaluation was available.
- No end-to-end map was rendered or visually reviewed in this build; recommendations for CRS, joins, overlap, legends, and exported artifacts require validation with the future task's actual data and installed GIS stack.
- API sources include a GeoPandas 0.11 versioned page and a development snapshot plus Matplotlib stable docs; verify package-version behavior before relying on optional arguments.
- This guide does not validate source data, geographic placement, statistical denominators, projection suitability for a particular region, or accessibility.
