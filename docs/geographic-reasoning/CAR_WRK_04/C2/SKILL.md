# Python multivariate thematic mapping

## Capability and scope
Use this guide to turn spatial features with two or more attributes into a clear, reproducible thematic map and to check what the map does—and does not—support. It covers vector GIS workflows, especially polygon choropleths and point/symbol combinations, using Python (GeoPandas, pandas, Matplotlib; optionally mapclassify). It does not assume a particular dataset, GIS library version, audience, or fixed map style. Inspect installed versions and the actual data before relying on API signatures. For raster, network, or formal spatial inference tasks, extend this guidance with domain-specific methods.

The goal is not to put the maximum number of variables on one page. The goal is to answer a stated comparison question with the least confusing encoding that retains the relevant information.

## Geographic relationship before multivariate display

**Two attributes are not automatically two dimensions of the same geographic phenomenon.** Before designing bivariate colors or layered symbols, articulate the substantive geographic relationship: co-occurring vulnerabilities, inequality in access, exposure and population, change over time, or complementary characteristics of an area.

Specify each variable's physical or social meaning, numerator/denominator and population universe, observation date, collection process and geographic support. A facility-location count and residents' risk rate may be reported for the same polygon but refer to different real populations and mechanisms. Check whether boundaries, missing areas or changed geography make the variables incomparable, and whether spatial aggregation could create an ecological pattern unrelated to individuals.

Choose the communication structure from the scientific inference: aligned small multiples for two distinct geographic processes, a bivariate choropleth only for meaningfully comparable areal patterns and a justified joint question, or separate symbol channels when the phenomena have different supports. A 3-by-3 bivariate palette is not automatically clearer or more scientifically valid than two maps. Confirm that a claimed high-high area is not produced by small denominators, sparse monitoring, classification or MAUP.

**Decision record:** proposed geographic relationship, each variable's observation/population support, scale and dates, possible confounding/aggregation bias, why joint encoding is warranted, classification/legend rules, and conclusions explicitly out of scope.

## 1. Start with the question and data semantics
Before plotting, establish:
- What comparison or relationship should a reader see? Is it individual distributions, places high/low on both measures, exceptions, or comparison across dates/groups?
- For each field: meaning, units, variable type (nominal/ordinal/quantitative), measurement level, spatial unit, time period, source, missing-value codes, and whether values are counts, rates, proportions, densities, or estimates.
- Geometry type and feature count; stable ID; CRS; intended output (screen/print), map extent and audience.

Do not treat two numeric columns as comparable merely because both are numbers. A count is not a rate; a percent and a raw total have different semantics. For a choropleth comparing unequal population or area units, consider a rate or density only when its numerator and denominator describe the same universe and answer the question. Check small denominators and uncertainty: normalization can make comparison more meaningful but does not stabilize noisy rates. Map counts when absolute workload/volume is the intended question, but consider proportional symbols or contextualizing population/area so large totals are not mistaken for intensity.

## 2. Choose design by purpose and variable type
Multivariate symbolization increases information density and reader effort. Select a design deliberately:

- **Two quantitative attributes on areas; joint pattern matters:** a bivariate choropleth can encode each variable with an ordered ramp, combining them in a two-dimensional color matrix. It can reveal high-high, low-low, and asymmetric combinations. Use a legible matrix legend with axes labelled for both variables and class ranges. Keep class count modest enough that colors and legend remain distinguishable; there is no universal number of classes or palette. Check color-vision accessibility and grayscale/low-quality reproduction. A mixed color is not self-explanatory.
- **Accurate independent reading or precise values matter; >2 attributes; or bivariate colors are confusing:** use aligned small multiples / coordinated univariate maps. For comparison, keep geographic extent, normalization, color meaning, and class breaks consistent where appropriate. Do not let independently classified maps imply direct magnitude comparisons when breaks differ.
- **Mixed variable types or point features:** use separable channels when they can be read independently—for example, category by shape/hue and quantitative value by size, or polygon fill plus a carefully restrained point overlay. Account for overplotting, symbol occlusion, perceptual size (area, not radius, should normally track a quantitative magnitude), and visual hierarchy. Avoid assigning one color channel conflicting meanings.
- **Many dimensions:** do not overload one map. Select a subset tied to the question, use small multiples, a linked view, or an interactive view. When multiple encodings are needed, provide a direct, archetypal legend showing representative combinations.

Bivariate choropleths are for categorized joint patterns, not a substitute for a statistical association test. Their classes hide within-class variation. Trumbo-inspired focal designs link color emphasis to the question (e.g. direct, inverse, or range relationships); choose emphasis intentionally rather than defaulting to a visually attractive palette.

## 3. Prepare, transform and classify data
1. Preserve a stable feature identifier and original fields. Check row count, unique IDs, data types, ranges, missingness and impossible values for every mapped variable. Convert sentinel missing codes explicitly; do not silently turn missing into zero.
2. Check geometry null/empty/invalid counts, geometry types, CRS and spatial extent. Resolve duplicate or mismatched IDs before joining. Use a key-based attribute merge for common IDs; use a spatial join only when location relationship is intended. Define expected join cardinality and spatial predicate. Inspect unmatched features and duplicated output rows.
3. Derive rates/ratios with explicit units and denominator checks. Verify zero, negative, missing and small denominators; retain numerator and denominator for audit. Do not apply logarithms, standardization, per-capita scaling, or other transforms without a substantive reason and a clearly labelled legend.
4. Inspect histograms/quantiles and outliers before choosing a classification. Equal intervals support fixed ranges; quantiles emphasize rank and often balance feature counts; natural breaks optimize within-dataset groupings. These produce different stories. Fixed meaningful thresholds are preferable when they exist. For maps compared over time/regions, reuse defensible common breaks and definitions rather than recalculating independently. Examine ties, duplicate breakpoints, empty classes, and outliers. Round break labels only if the rounding does not change class membership.
5. Keep missing/unavailable data visibly distinct from the lowest class and explain it in the legend. Do not drop missing geographies without noting them.

## 4. Python implementation patterns
Inspect packages and data first (`geopandas.__version__`, `pandas.__version__`, `gdf.crs`, `gdf.geom_type`, `gdf.geometry.is_valid`, IDs). GeoPandas' `plot(column=...)` makes a basic choropleth; `scheme=` classification requires optional `mapclassify` in the documented API. APIs and legend behavior vary by version: check local docs/signatures and run a small plot before scaling up.

Illustrative univariate plot pattern (adapt column names and options to installed versions):

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(9, 7))
gdf.plot(
    column="rate_a", ax=ax, legend=True,
    scheme="Quantiles", k=3, cmap="Blues",
    missing_kwds={"color": "lightgrey", "label": "No data"},
    edgecolor="white", linewidth=0.25,
)
ax.set_axis_off()
ax.set_title("Rate A by area (units and period)")
fig.tight_layout()
fig.savefig("map.png", dpi=300, bbox_inches="tight")
```

Treat this as a template, not a guaranteed universal snippet: the classifier name, `k`, `missing_kwds`, legend options and dependencies are version-sensitive. For a bivariate map, calculate class labels for each variable explicitly, create a documented mapping from each `(class_a, class_b)` pair to a palette color, then draw polygons by pair or assign a color column. Build a 2D swatch legend whose row/column orientation and low-to-high labels match that mapping. Do not assume that plotting two ramps automatically creates a correct bivariate scheme. Assert that every non-missing feature receives exactly one valid pair/color and that missing records are separate.

For joins, retain the geometry-bearing GeoDataFrame on the left of an attribute merge, use an explicit key, and use pandas merge validation where supported (e.g. `validate="one_to_one"` or `"many_to_one"`). Confirm row counts and IDs afterward. A spatial join/overlay may create multiple matches; never silently drop or arbitrarily select one without a stated aggregation rule. Transform CRS with `to_crs` only when source CRS is correctly known; do not assign a CRS to coordinates just to make operations run. Choose an appropriate projected CRS for metric distances/areas and avoid treating degrees as planar units.

Use a fixed random seed for any stochastic placement/generalization and record it. Keep transformations, class breaks, palette mapping, source data/date, CRS, code and output settings reproducible. Export high enough resolution but verify actual output dimensions and readable text; DPI alone does not guarantee legibility.

### Geography-specific interpretation challenge

Trace one visually prominent joint high-high unit and one spatially discordant unit back to original values, denominators, time and location support. Review whether unequal boundaries, small population estimates, missing neighborhoods or classification change the apparent association. If the same spatial pattern disappears under a defensible support or source-vintage harmonization, disclose this dependence. Do not infer that the same individuals experience both conditions merely because the polygon has two high values.

## 5. Verification checklist (test the map, not just the code)
**Data and spatial integrity**
- Confirm input/output feature counts, unique IDs, join unmatched counts and expected cardinality. Inspect representative records from low, high, boundary and missing cases.
- Verify CRS is defined and geographically plausible, geometry validity/nulls are understood, and plotted extent is correct. Check alignment with a trusted boundary/basemap only when appropriate.
- Recompute sample derived values from source numerator/denominator and check units, missingness, and denominator edge cases.

**Classification and encoding**
- Compare class assignment against documented breaks, including exact break values, minimum/maximum, ties, NaNs, and out-of-range values. Report counts in each class and identify empty classes.
- For bivariate maps, verify all combinations map to intended colors and matrix legend positions. Verify a few known low-low, high-high, and mixed examples from raw values through class pair to map color.
- For small multiples, check breaks, units, extents and semantics are comparable; class schemes that differ may be appropriate for a specific purpose, but disclose that they are not direct magnitude comparisons.

**Rendered communication**
- Inspect the saved image at its actual final size (not just notebook zoom). Check title, units, date, sources, legend orientation/ranges, missing-data key, boundaries, labels, scale/extent and whitespace. Make sure the smallest features and symbols remain visible and that layers do not obscure data.
- Check the palette under common color-vision deficiencies or grayscale where relevant. Ask a reader unfamiliar with the map to decode example locations from the legend; if they cannot, redesign or simplify. Compare a small-multiple alternative when the joint encoding is ambiguous.
- Save and inspect the actual exported file; a successful Python call or attractive preview is not proof that the output is correct.

## 6. Interpret cautiously and report
Maps show patterns in the particular variables, spatial units, period, definitions and classifications supplied. An aggregate-area association does not imply individual-level behavior; changing boundaries/scale may alter patterns (MAUP). A map alone establishes neither causation nor statistical significance. Label conclusions as visual/descriptive unless supported by separate analysis. Disclose data vintage/source, spatial units, transformation and denominators, class method and exact breaks, missingness/uncertainty treatment, projection, and any comparability caveats. If important metadata are unavailable, state assumptions and restrict claims; a descriptive map may still be useful if it is clearly bounded.

## Evidence and limitations
The guidance draws on Nelson (2020), UCGIS GIS&T Body of Knowledge, *Multivariate Mapping* (DOI: 10.22224/gistbok/2020.1.5); Foster (2019), UCGIS GIS&T Body of Knowledge, *Statistical Mapping (Enumeration, Normalization, Classification)* (DOI: 10.22224/gistbok/2019.2.2); Strode et al., *Operationalizing Trumbo’s Principles of Bivariate Choropleth Map Design*, Cartographic Perspectives 94, DOI: 10.14714/CP94.1538; and the GeoPandas User Guide pages on choropleths and merging data. GeoPandas docs are rolling stable documentation and this build did not test code against every installed GIS stack. The example is an illustrative API pattern, not a validated executable helper. No independent evaluation, rendered-map test, or executable check suite has been run for this skill build.

## Decision rules and supporting evidence

### select-design

When: When encoding multiple attributes, first state the comparison/question and variable types; if readers must compare precise values or variable count/geographic density makes one symbol system hard to decode, especially beyond two quantitative variables,

Action: First establish what geographic relationship between the two phenomena is scientifically meaningful, whether both measurements describe compatible populations, periods and areal supports, and whether an area-level association can be interpreted without ecological inference. Select coordinated small multiples for distinct processes or a bivariate choropleth only when joint areal variation is the actual question; provide a correctly labeled 2D legend and comparable classifications. For mixed types or dense point data, consider separable channels (e.g. size for quantity and hue/shape for category) only if symbols remain legible; avoid layering more channels than readers can decode.

Limits: No universal class count, palette, or design exists. Bivariate colors can be ambiguous and classed maps hide within-class variation; test at intended display size and with intended audience. Do not imply statistical dependence or causation.

Check: Describe candidate alternatives and why selected. Check that legend lets a reader decode each variable and joint combinations, verify expected class combinations/colors render, inspect at final size and grayscale/color-vision simulation where possible, and compare side-by-side maps if one variable is unreadable.

Sources: [UCGIS GIS&T BoK | [CV-04-012] Multivariate Mapping](https://gistbok-ltb.ucgis.org/current/print/concept/CV-04-012), [Operationalizing Trumbo’s Principles of Bivariate Choropleth Map Design](https://cartographicperspectives.org/index.php/journal/article/download/1538/1819?inline=1)

### normalize-classify

When: Before classifying numeric map attributes, determine whether each is a count, rate, ratio, density, or measurement and its relevant population/time universe; if comparing units with different denominators or area sizes,

Action: Map an appropriate normalized measure when it answers the question (matching numerator universe to denominator); do not divide blindly or convert a count to a rate without denominator semantics. Inspect missing, non-finite, zero/negative denominators, distribution, outliers and ties. Choose classification based on audience and comparison: quantiles for rank/approximately balanced feature counts, equal intervals for meaningful fixed ranges, natural breaks for within-dataset clusters, or justified fixed thresholds. For comparable maps across time/regions, hold class breaks constant. Keep missing separate, document bins/transforms, and test every class assignment.

Limits: Normalization does not solve small-denominator instability or ecological fallacy. Classification is a communication choice, alters apparent pattern, and should not be chosen merely because API defaults work. Suppress or flag unstable estimates only using defensible domain rules.

Check: Reconcile transformed values to input data for sampled rows and check denominator semantics, feature counts per bin, extrema, ties and empty bins. Confirm temporal/region comparisons use consistent definitions and thresholds. Report raw data range, valid and missing count, transform and class breaks.

Sources: [UCGIS GIS&T BoK | [CV-03-005] Statistical Mapping (Enumeration, Normalization, Classification)](https://gistbok-ltb.ucgis.org/current/print/concept/CV-03-005), [UCGIS GIS&T BoK | [CV-03-005] Statistical Mapping (Enumeration, Normalization, Classification)](https://gistbok-ltb.ucgis.org/current/print/concept/CV-03-005)

### spatial-prep

When: When preparing geometry and thematic attributes for a map,

Action: Preserve a stable feature ID; inspect CRS, geometry types/validity, extents and duplicates. Use an attribute merge for shared IDs or spatial join only when location relationship is intended; define expected join cardinality and predicate, project to an appropriate common CRS before planar operations, and inspect unmatched/duplicated records before plotting. Preserve geometry as GeoDataFrame and verify representative IDs/values visually and tabularly.

Limits: Spatial relationships at boundaries can be ambiguous; point-in-polygon predicates and overlay cardinality must be chosen for application. Do not repair invalid geometry silently or reproject unknown CRS; note source accuracy and scale.

Check: Assert CRS is defined and expected, compare row counts and unique IDs before/after join, check unmatched keys and duplicated IDs, validate geometry, and inspect selected joined records and map extent.

Sources: [Merging data — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/mergingdata.html), [Merging data — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/mergingdata.html)

### interpret-limits

When: When presenting patterns from aggregated geographic units or composite classes,

Action: Describe only the mapped units, variables, time period, definitions and visible spatial patterns. State that aggregate relationships do not establish individual-level characteristics, causation, or statistical association; flag dependence on spatial scale/aggregation, uncertain or unstable estimates, and classification choices. Include source, CRS/projection where relevant, data vintage, numerator/denominator, class thresholds and missing-data treatment. Verify claims against underlying data or separate analyses before extending them beyond descriptive mapping.

Limits: A map is not a significance test, causal model, or measure of individual-level behavior. The specific impact of spatial aggregation and uncertainty requires domain-specific sensitivity analysis or inference beyond this skill.

Check: Audit every caption/conclusion against unit, time, definitions and analytical evidence; reject causal or individual-level language unsupported by separate analysis. Review map plus source data for completeness and note uncertainty/aggregation limits.

Sources: [UCGIS GIS&T BoK | [CV-03-005] Statistical Mapping (Enumeration, Normalization, Classification)](https://gistbok-ltb.ucgis.org/current/print/concept/CV-03-005), [UCGIS GIS&T BoK | [CV-04-012] Multivariate Mapping](https://gistbok-ltb.ucgis.org/current/print/concept/CV-04-012)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance: no executable helpers or runnable tests are included; the independent check suite was unavailable.
- Illustrative GeoPandas plotting code was not executed against a pinned GIS environment; GeoPandas/mapclassify/Matplotlib APIs and legend behavior vary by version.
- No independent external review or evaluation on unseen mapping tasks has established correctness or improvement.
- Guidance is primarily vector-focused; raster, interactive, advanced spatial statistics, uncertainty estimation and domain-specific suppression require additional methods.
