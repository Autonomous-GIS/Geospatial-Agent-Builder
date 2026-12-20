# Python GIS agent: choropleth mapping

## Purpose and scope

Use this guidance to make defensible choropleths of polygonal enumeration units in Python: inspect data, prepare a meaningful indicator, classify and encode it, implement a static or interactive map, and verify the result. It assumes the user wants a thematic map, but does not assume a dataset schema, audience, jurisdiction, library version, or output format. Ask when a choice materially changes the result; otherwise state the assumption and proceed. It does not cover raster thematic maps, point density, causal inference, or every detail of publication cartography.

A choropleth assigns color to polygons according to an associated attribute. It communicates geographic patterns in area-level summaries, not the distribution of individuals or a continuous phenomenon at every location. Administrative boundaries may not align with the process being mapped; call this out rather than implying that they do.

## Geographic reasoning governs choropleth parameters

A choropleth is a hypothesis about how a geographic quantity should be compared *between areal units*, not merely a classification of numbers. Before selecting a classifier, palette or projection, establish the phenomenon and its observation process: the population or physical process, numerator and denominator, reference period, geographic unit and boundary vintage. If the question concerns people or events rather than territorial area, determine whether polygons are the right representational support or whether symbols, point patterns or another display better expresses it.

**Choose the geographic comparison before a numeric parameter:** fixed thresholds answer questions about a meaningful standard; common breaks support comparisons between dates or regions; quantile classes show within-map rank and cannot independently demonstrate a temporal increase; natural breaks describe one sample's distribution. Small-population outliers, sparse observation coverage, land-area dominance, MAUP and administrative border discontinuities may create apparent spatial structure. Inspect the raw values and local geographic context before presenting a dark polygon as a hotspot.

**Required method record:** geographic phenomenon and areal support, count/rate construction and denominator, source/boundary vintages, question-specific class/normalization rationale, possible scale or observation artifacts, and interpretation limits. If comparability is not established, label the map as descriptive rather than forcing a quantitative conclusion.

## 1. Decide whether the data are map-ready

Before styling, establish what each row and polygon represents. Inspect columns, types, nulls, value ranges, geographic identifiers, source, date, units, and definition. Check geometry type, empty/invalid geometries, CRS, and the geographic coverage. A CRS label is not proof that coordinates are in that CRS; do not assign a new CRS merely to make a plot look right. When reprojection is needed, identify the source CRS and transform with GeoPandas `to_crs`.

**Make the indicator interpretable.** Raw totals often reflect the size or population of the area, so do not shade totals by default. If the question concerns prevalence, burden per population, density, or composition, calculate an appropriate rate, density, proportion, or other per-unit summary. Verify that numerator and denominator share geography, period, and a defensible population at risk; document units and scaling (for example, per 1,000). Totals can be appropriate when totals are truly the question, but area dominance can mislead; consider proportional symbols or another encoding. Phenomena not meaningfully attributable to the enumeration areas may need a different map type.

**Join defensively.** Normalize key formats only when semantically justified (e.g., preserve leading zeroes in codes); check uniqueness and cardinality on both sides, unmatched records, duplicates, row counts before/after, and geometry coverage. Never accept a many-to-many join silently. Missing value, zero, suppressed value, not applicable, and unmatched polygon are different states. Do not fill nulls with zero unless the source definition explicitly means zero.

Do not stop every descriptive map because metadata are imperfect: map what is supported, clearly mark unknowns, and state unresolved assumptions. Stop short of unsupported interpretation when key, denominator, geography, or time period is materially ambiguous.

## 2. Choose classification for the task, not by habit

Determine first which geographic difference the viewer is entitled to infer—threshold attainment, magnitude of change, within-map rank or general distribution—and whether the compared areas, populations and periods are commensurable. Only then examine the numeric distribution (quantiles/histogram, skew, outliers, ties) and select color groups that preserve the intended geographic comparison. Use a continuous sequential color scale when the display and medium support it and precise ranges are not the goal. For discrete classes, common options include:

- **Quantiles:** distribute approximately equal numbers of features among classes; useful for relative ranking or when readers need similarly sized groups. Can put almost identical values on opposite sides of a break, and class ranges can vary greatly.
- **Equal interval:** divide the numeric range into equal-width ranges; useful when equal differences in value should have equal class widths. Skew/outliers can leave classes empty or crowd most observations into one class.
- **Natural breaks / Jenks:** seek clusters within the observed sample; can reveal structure in that dataset, but breaks are sample-dependent and should not be treated as universal thresholds or compared naively between maps.
- **Defined thresholds:** use policy, scientific, or operational cutoffs when they have substantive meaning. This is often preferable for repeat reporting or map comparisons; label breaks and units precisely.

No method is universally best. Choose a legible number of classes appropriate to the audience and data, not a magic fixed count. Inspect class counts and actual boundaries, including empty classes, ties, extreme values, and boundary inclusion. If a changed scheme changes the takeaway, report that sensitivity. For small or constant-valued samples, avoid requesting more meaningful classes than the values support. A justified transformation or custom breaks may help a strongly skewed distribution, but disclose the transformed values and keep labels meaningful. Visual classes do not imply significance or natural boundaries in the phenomenon.

For side-by-side maps (years, regions, groups), use a common indicator definition, units, and fixed breaks/color mapping when comparison is intended. Reclassifying each panel independently may emphasize each panel's internal rank while concealing absolute changes. If independent classification is deliberate, label it clearly.

## 3. Encode clearly

- Use an ordered **sequential** ramp for low-to-high magnitude. Use a **diverging** ramp only when a meaningful midpoint (e.g., zero change or a policy threshold) separates two directions. Avoid a rainbow for ordered values. Make the visual direction and legend semantics agree.
- Give attribute no-data a distinct neutral color and a legend entry, not the lowest class. Distinguish no data from zero and, when relevant, suppression/not applicable. In GeoPandas, explicit missing-value plotting options vary with version; check the installed API. An explicit second plotting layer or separate missing-feature layer is a fallback, but verify overlay order and legend.
- Include a descriptive title, indicator, units, geographic/time scope, source, and clear class labels. A legend should reflect actual break intervals and include no-data. Avoid excessive precision and ambiguous inclusive endpoints.
- Choose map projection for the extent and purpose. Equal-area projections are generally appropriate when comparing areas across broad extents because they preserve relative area; a web map may require Web Mercator for tile alignment, but it distorts area. State or otherwise account for that tradeoff. Do not use area measurements in degrees; use a suitable projected CRS or geodesic method.
- Use unobtrusive polygon boundaries, a suitable extent, and context needed to locate the geography. Large polygons dominate visual attention even when every polygon has equal analytical weight. Insets or small multiples may help, but do not obscure data.
- Check readability at intended output size, including color-vision accessibility, grayscale/contrast, and small polygons. Inspect the actual rendered image/interactive view rather than trusting code or palette labels.

## 4. Implement in Python

Common static workflow: `geopandas.read_file` for vector data, pandas/GeoPandas joins and calculations, GeoPandas `.plot` with Matplotlib for static maps, and optionally `mapclassify` for named schemes. Use Folium/Leaflet or another appropriate stack for interactive delivery. These are options, not requirements; test against installed package versions and deployment needs. GeoPandas' core pattern is to plot with `column=` for the value driving fill and `legend=True` for a legend. Classification arguments and no-data legend behavior have changed across versions, so inspect the installed API/docs rather than cargo-culting an old snippet.

Illustrative static pattern (not a complete pipeline; replace placeholders and validate API/version):

```python
import matplotlib.pyplot as plt

# gdf has one polygon per area; value is a numeric, validated indicator.
# Make and verify the CRS choice before plotting.
fig, ax = plt.subplots(figsize=(9, 7))
gdf.plot(
    column="value",
    ax=ax,
    legend=True,
    cmap="YlOrRd",          # sequential example only; choose for semantics
    scheme="Quantiles",     # requires compatible mapclassify installation
    k=5,                     # illustrative, not a universal class count
    missing_kwds={"color": "lightgrey", "label": "No data"},
    edgecolor="white",
    linewidth=0.2,
)
ax.set_axis_off()
ax.set_title("Indicator, geography and period (units)")
fig.savefig("choropleth.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

Check that `scheme`, `k`, and `missing_kwds` are supported by the installed GeoPandas; inspect classification package requirements. For exact thresholds, use a supported user-defined classifier or explicitly assign categories with careful interval semantics and matching legend. Do not show a continuous colorbar for discrete classes unless it communicates the breaks correctly. For interactive maps, verify hover values, legend, null styling, and behavior after export/deployment, not only notebook appearance.

### Geographic interpretation and recovery gate

Trace at least one prominent high/low unit and any sharp border contrast to source values, population or exposure denominators, missing/suppressed records and geographic boundaries. If a spatial conclusion changes under a defensible classification, boundary vintage or geographic support, report that dependence instead of choosing the most visually compelling output. A map with perfect class counts can still be scientifically misleading if a numerator and denominator have different populations, if an administrative unit hides within-area variation, or if source sampling produces an apparent cluster. Diagnose those causes before restyling or removing unusual values.

## 5. Verify correctness and report outcomes

A successful workflow leaves a map and enough diagnostics to reproduce its interpretation. Verify the following, proportional to stakes:

1. **Data invariants:** expected features and keys retained; no unintended duplicate or missing join; counts of unmatched rows and polygons accounted for; mapped value is numeric and has plausible min/max; null and zero counts reported. Independently recompute a few ratios and inspect source units/period.
2. **Spatial integrity:** geometry/CRS understood; geometries are not unexpectedly empty/invalid; map extent and relative location make sense. Compare a known location or boundary where possible. Confirm transformation changes coordinates as expected, not just metadata.
3. **Classification:** breaks computed on exactly the values shown; class counts sum to the nonmissing mapped feature count; min/max and values on break boundaries land as intended; no surprise empty bins; labels agree with actual intervals. Compare a plausible alternative or fixed-threshold version when interpretation is consequential.
4. **Rendering:** inspect saved output at target dimensions; verify all intended areas are visible, no-data is distinct, legend/title/units are correct, colors progress in the intended direction, and small features/borders/labels are legible. Reopen exported files or view the published interactive map as appropriate.
5. **Reproducibility:** record source and date, indicator formula/units, CRS, classification method and parameters/breaks, package versions, and output settings. Save a machine-readable result when useful.

Report expected outcome as a descriptive pattern of area-level values, with caveats about aggregation, uneven polygon sizes, data quality, classification choices, and uncertainty. Do not infer individual-level behavior, causality, or significance from color patterns alone. Where assumptions remain, name them and distinguish them from verified facts.

## Optional tested helper

`choropleth_checks.py` provides a dependency-free `audit_breaks(values, bounds)` for explicit increasing upper bounds. It reports class counts, missing (`None`/NaN), values above the last bound, valid count, and observed minimum/maximum. Its bins are `(-inf, b0]`, then `(previous, next]`; values above the final bound are flagged instead of silently folded into the last class. Use it only when those boundary semantics match your classifier, and adapt/test if the classifier uses different endpoint rules. It audits, but does not select, breaks.

## Evidence and implementation note

The linked recorded rules and references provide source-specific support for normalization, GeoPandas plotting/legend concepts, classification as simplification, and equal-area projection considerations. The specific classifier tradeoffs and cartographic choices here are practical method guidance, not a single mandated standard. API examples are illustrative and have not been executed in a user-specific environment; verify version-dependent arguments before use.

## Decision rules and supporting evidence

### normalize-geography-data

When: When selecting an attribute for polygon shading, or when joining a non-spatial table to polygons.

Action: Map a meaningful value for the enumeration units: rates, proportions, densities, or other comparable per-unit summaries when the question calls for them, rather than raw totals by default. Verify numerator, denominator, units, time period, and geographic key. Use a stable one-to-one join key and inspect unmatched/duplicate records before accepting the join.

Limits: Raw totals can be appropriate only when totals are themselves the intended quantity and the areal visual bias is acknowledged; choropleth shading is not a substitute for proportional symbols for totals. Some phenomenon may not be meaningfully attributable to administrative polygons. Don't turn missing denominators into zero; document aggregation and numerator/denominator compatibility.

Check: Check unique IDs on both tables, join indicator/unmatched counts and row counts; independently recompute a sample of normalized values; confirm resulting units and missing-value counts against source metadata.

Sources: [Chapter 3 Part 1 - Choropleth Maps | Introduction to Cartography](https://alg.manifoldapp.org/read/introduction-to-cartography/section/c3c06272-8b8b-49e7-a957-da0d06550b73)

### choose-classifier-deliberately

When: When continuous data has more distinct values than can be legibly shown individually.

Action: Define the geographic question, observation support, population denominator and whether the aim is within-map rank, shared cross-map magnitude, or a scientific/policy threshold. Then match classification to the supported comparison and distribution: quantiles for within-map ranking, equal intervals for meaningful equal numeric steps, Jenks for this sample's distribution, and user-defined fixed breaks for externally meaningful thresholds. Fixed breaks are preferable for comparisons across maps. Inspect break values, counts and outliers, and test alternatives when conclusions depend on class boundaries.

Limits: These are tendencies, not universal prescriptions. Quantiles can split similar values and mask magnitude; equal intervals may leave empty classes under skew; Jenks is sample-dependent and does not make classes comparable between datasets. Handle ties, small/constant samples and missingness explicitly. Disclose transformations and avoid implying statistical significance.

Check: Compute breaks on precisely the nonmissing mapped values; check class counts including empty classes, min/max and boundary assignments. Test plausible alternatives and use fixed breaks for cross-map comparisons. Verify classifier API against installed versions.

Sources: [Chapter 3 Part 1 - Choropleth Maps | Introduction to Cartography](https://alg.manifoldapp.org/read/introduction-to-cartography/section/c3c06272-8b8b-49e7-a957-da0d06550b73)

### classifier-method-tradeoffs

When: When a map's interpretation depends on how numeric values are grouped.

Action: Treat classifier choice as an analytical decision: inspect class ranges and counts, compare schemes, and prefer fixed meaningful breakpoints for comparable maps.

Limits: Do not mistake the name or output of a classifier for an objectively correct categorization; methods summarize and simplify data.

Check: Inspect actual map legend and the assigned class per feature, including boundary values and empty classes; compare credible alternatives if they alter interpretation.

Sources: [Chapter 3 Part 1 - Choropleth Maps | Introduction to Cartography](https://alg.manifoldapp.org/read/introduction-to-cartography/section/c3c06272-8b8b-49e7-a957-da0d06550b73)

### encode-and-project

When: When deciding a projection, color ramp, legend, and missing-data appearance for a choropleth.

Action: Use an equal-area projection when regional shape and area comparison matter, especially over large extents; select a sequential ramp for ordered low-to-high values and a diverging ramp only when a meaningful reference midpoint exists. Provide clear class intervals, units, title, source/time context, and a distinct neutral style/legend key for missing values. Inspect the rendered map for legibility and misleading area dominance.

Limits: No projection is right for all extents or purposes; for web tiles, conformal Web Mercator may be required but distorts area, so disclose its use when relevant. Palette perception and accessibility should be tested in the final output, not inferred from a color name. Missing is not zero; class categories are not inherent boundaries in the phenomenon.

Check: Render and inspect at intended output size; check that map units/projection fit the extent, legend encodes all classes and no-data distinctly, and ramp direction/reference aligns with indicator semantics. Test color contrast and grayscale/color-vision accessibility.

Sources: [Chapter 3 Part 1 - Choropleth Maps | Introduction to Cartography](https://alg.manifoldapp.org/read/introduction-to-cartography/section/c3c06272-8b8b-49e7-a957-da0d06550b73)

### reproducible-map-implementation

When: When creating a map in Python with GeoPandas or a related library.

Action: Set CRS, column, classification and legend choices deliberately; validate geometry and data first. Explicitly style attribute no-data; separate missing geometries from missing attributes. Save output with explicit dimensions/resolution and record library versions and class breaks. Treat examples as patterns and verify actual signatures for installed versions.

Limits: GeoPandas, mapclassify, Matplotlib, and interactive library APIs evolve; no one code snippet fits all versions. Never relabel coordinates as a new CRS as a substitute for transformation; use to_crs only when source CRS is known.

Check: Assert input/output feature and key counts, check CRS before and after transformation, compare classifier counts against mapped records, render and inspect the saved image, and record versions and explicit nondefault parameters.

Sources: [Mapping and plotting tools — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/mapping.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The helper's checks are self-authored arithmetic cases, not an independent reference suite or GIS integration test.
- The GeoPandas plotting example is illustrative and was not run against a specified user dataset or a pinned GeoPandas/mapclassify version; verify version-dependent arguments in the target environment.
- Classification and cartographic choices are conditional guidance, not a universal mapping standard; suitability depends on variable definition, audience, and intended comparison.
- No independent evaluation establishes correctness or improvement over a baseline; the skill should be checked against real, representative mapping tasks.
