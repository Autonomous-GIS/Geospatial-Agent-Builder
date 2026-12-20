# Python GIS Agent Skill: Choropleth Mapping

## Purpose and scope
Create, explain, and quality-check choropleth maps: polygon areas are shaded according to an associated numeric attribute. Use this skill for statistical area maps in Python (usually GeoPandas, mapclassify, Matplotlib). A choropleth communicates area-level values, not within-area distributions or point locations.

## GIScience-first map validity contract

**A scientifically faithful choropleth starts with the phenomenon, not the polygon fill.** First identify whether a value represents resident counts, events, a rate among an at-risk population, a modeled index, or an administrative total, with its observation time and areal support. The value does not describe each location or individual inside its polygon.

Define whether the question concerns total burden, prevalence, a benchmark or spatial difference, and use an appropriate denominator when comparing unequal exposure or populations. Consider MAUP, uneven polygon size, missingness, changed boundaries, and reporting-location bias before selecting a classifier. A sharp border contrast need not represent an abrupt real-world discontinuity.

Choose classes by the geographic inference: an externally meaningful threshold for evaluation, common breaks for longitudinal comparison, rank classes for within-sample ordering, and continuous ramps when hard class edges would mislead. Check actual values near boundaries and the effects of small denominators. High colors are not tests of significance.

**Required explanation:** geographic question, observed population or process, unit/vintage, numerator/denominator, classification rationale, uncertainty, and what the displayed pattern cannot establish.

## Core decisions

1. **Map a meaningful area-comparable quantity.** Prefer rates, percentages, ratios, densities, or another normalized measure when polygon populations/exposure/opportunity differ. A raw count often maps where more people live rather than individual risk or prevalence. If calculating a rate, verify numerator/denominator definitions, units, time period, geographic coverage, denominator > 0, and whether aggregation should be a ratio of sums rather than an unweighted mean of local rates. Keep counts available for context.
2. **Choose classification after defining the geographic comparison.** Decide whether readers need policy thresholds, fixed cross-time comparison, within-map rank, or continuous variation. Inspect population/area support and the distribution before selecting classes; document scheme, class count, exact breaks and geographic interpretation limits.
3. **Use an appropriate color progression.** Sequential single-hue/light-to-dark palettes for ordered low-to-high values; diverging palettes only when a meaningful midpoint (e.g. zero or policy target) separates below/above; qualitative palettes are not for ordered magnitudes. Check colorblind legibility, contrast, print/grayscale behavior, and perceptual ordering. Avoid implying precise values from color.
4. **Make missingness explicit.** Distinguish no data, suppressed data, zero, and not applicable; never silently convert nulls to zero. Give missing/suppressed areas a neutral, visibly distinct fill and explain them.
5. **Map context and projection.** Check CRS, geometry validity, joins, coverage, and scale. For regional comparisons, choose a suitable projected CRS; for area-focused maps, an equal-area projection is often preferable. CRS is not usually needed to color polygons, but it matters for spatial operations, scale, and map shape/area interpretation.

## Classification methods: when to use them

- **Equal interval:** split the numeric range into equal-width intervals. Readable and comparable where numeric steps have meaning; skew/outliers can leave most features in few classes or create empty classes.
- **Quantiles:** approximately equal number of features per class. Useful for rank-based comparison and balanced visual class counts; values in a class can be very different, and ties can yield uneven or duplicate breaks.
- **Natural breaks / Fisher–Jenks:** seek clusters by reducing within-class variation; useful for exploring one skewed distribution. Breaks are data-dependent, may hide continuity, are not inherently meaningful thresholds, and typically cannot be compared across dates/regions if recalculated independently.
- **Standard deviation / diverging around a reference:** use when distance from a meaningful mean/target is the question and assumptions/interpretability fit. Label reference and units; skew may make standard-deviation classes unhelpful.
- **Percentiles / policy thresholds / user-defined:** use when categories have external meaning, established standards, or strict cross-map comparability. Choose and document thresholds before interpreting results; verify they cover the observed range and do not create unintended empty classes.
- **Head/tail breaks and other specialized classifiers:** use only when distributional assumptions and audience needs justify them; explain unfamiliar class semantics.

There is no universally best scheme or fixed best number of classes. A small number (often around 4–7) is a practical starting point, not a rule. Inspect the histogram, unique values, skew, outliers, ties, and class counts; compare a few plausible schemes. For a time series or side-by-side regions, use common fixed breaks and a consistent palette, units, and extent. Do not independently recompute quantiles/natural breaks if the goal is direct comparison.

## Workflow

1. **Clarify purpose and audience:** question, geography, dates, intended comparison, variable meaning and units, and whether the map is exploratory or for publication.
2. **Inspect data:** required polygon layer, unique stable area ID, attributes, CRS, row count, geometry types/validity, duplicate IDs, nulls, numeric dtype, value range, duplicates/ties, and spatial coverage.
3. **Join and validate:** use explicit join keys and expected cardinality; compare feature counts before/after; detect unmatched rows, duplicated joins, and null changes. Ensure one observation per mapped polygon unless aggregation is deliberate.
4. **Derive measure carefully:** document formula, denominator, units, zero-denominator policy, and temporal/geographic alignment. Do not map raw population counts as per-capita rates.
5. **Select classification and color after evaluating geographic evidence:** check that values, denominators and boundaries support the comparison; then choose breaks suited to substantive distinctions. Inspect class-edge cliffs, large-area visual dominance and missing/suppressed coverage separately from valid zeros.
6. **Render readable map:** title with subject/place/time; legend with variable and units, class intervals, and missing-data key; useful context/boundaries and scale where appropriate; restrained outlines; suitable projection/extent; source and method note.
7. **Validate output:** perform the checks below, inspect the rendered image, and save breaks, scheme, CRS, data provenance, and code/version for reproducibility.

## Python implementation pattern

Typical dependencies: `geopandas`, `mapclassify`, `matplotlib`, `pandas`, `numpy`. GeoPandas accepts mapclassify schemes via `plot(..., scheme=..., k=..., legend=True)` when mapclassify is installed. `classification_kwds` passes scheme-specific options. GeoPandas/mapclassify APIs can vary by version; check installed documentation and test the plot call.

```python
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt

value = "rate_per_1000"
# gdf is a GeoDataFrame already joined to one record per polygon.
assert gdf.geometry.notna().all()
assert gdf["area_id"].is_unique
x = gdf[value]
# Coerce only if appropriate; investigate unexpected nonnumeric values.
x = __import__("pandas").to_numeric(x, errors="coerce")
gdf = gdf.assign(_map_value=x)
valid = gdf["_map_value"].notna() & np.isfinite(gdf["_map_value"])
assert valid.any(), "No finite values to map"

fig, ax = plt.subplots(figsize=(10, 8))
gdf.loc[valid].plot(
    column="_map_value", scheme="Quantiles", k=5,
    cmap="YlOrRd", linewidth=0.15, edgecolor="white",
    legend=True,
    legend_kwds={"label": "Rate per 1,000 people", "fmt": "{:.1f}"},
    ax=ax,
)
# Draw no-data polygons separately so they cannot be mistaken for zero.
gdf.loc[~valid].plot(color="#d9d9d9", edgecolor="white", linewidth=0.15, ax=ax)
ax.set_title("Example rate by area, 2024")
ax.set_axis_off()
plt.tight_layout()
```

For fixed breaks in comparable maps, use `scheme="UserDefined"` and `classification_kwds={"bins": [...]}` (confirm the installed GeoPandas/mapclassify signature). The `bins` are upper bounds; choose all class bounds deliberately and use the exact same values for all maps. For precise control, construct a `mapclassify` classifier on the valid values, inspect its `bins`, `counts`, and `yb`, and use its assignments consistently for mapping and legend labels. Avoid manually rounding breaks before classifying; round only presentation labels, preserving enough precision that adjacent intervals are unambiguous.

## Assumptions and limitations

- Polygon-level values are comparable and correctly associated to polygons.
- The variable and its denominator are meaningful and consistently defined across all features.
- Class intervals and colors communicate relative levels, not causal effects or within-polygon homogeneity.
- Areal aggregation can conceal within-area variation and is subject to the modifiable areal unit problem and ecological fallacy. Avoid claiming individual-level patterns from area summaries.
- Class boundaries are analytic/display choices; nearby values on opposite sides may look sharply different, while quite different values within one class look the same.
- Rates based on small denominators can be unstable; consider uncertainty, suppression rules, or appropriate statistical smoothing for the analytical task rather than presenting unstable rates as exact.

## Common errors and remedies

- **Counts used to imply risk/prevalence:** normalize with a justified denominator or explain that the map represents totals.
- **Bad denominator / divide-by-zero / inappropriate averaging:** validate units and denominator; explicitly handle zero/unknown denominators; aggregate numerator and denominator separately when required.
- **Nulls treated as zero or omitted silently:** preserve and symbolize no-data/suppressed/not-applicable distinctly; report counts.
- **Join expands/reduces features:** check key uniqueness, unmatched keys, expected output row count, and mapped feature count.
- **Classification creates empty classes or misleading breakpoints:** inspect class counts, ties, unique-value count, and actual values; reduce `k`, select another method, or use justified fixed thresholds.
- **Maps across dates use changing breaks:** define shared breaks/palette/range before comparison; note clipping/out-of-range handling.
- **Legend labels do not match values or interval closure:** use classifier-generated bins/labels, inspect boundary cases, and avoid misleading rounding.
- **Wrong CRS or invalid geometries:** inspect `gdf.crs`, reproject (not merely relabel) when needed, validate/fix geometries cautiously, and check map extent after transformation.
- **Tiny polygons disappear, boundaries dominate, or colors are inaccessible:** adjust outline width, figure/DPI, extent, palette, and use inset/generalization if justified.
- **Plot library/version mismatch:** inspect package versions and supported `plot` arguments; use explicit classifier assignments and Matplotlib where necessary.

### Geography-specific falsification checks

Trace a high- and a low-valued area to its original measurement, denominator, source period and boundary. Test small-denominator rates, small but densely populated polygons, and anomalous administrative border patterns when relevant. Compare an alternative defensible classification if a claimed hotspot depends on breaks. If missing observation coverage, shifting support or classification drives the result, qualify the scientific interpretation rather than merely restyling the figure.

## Verification checklist

- Feature and join audit: source count, output count, unique polygon IDs, unmatched and duplicate joins, geometry null/validity, CRS.
- Data audit: numeric finite values, missing/suppressed/zero counts, min/max, units, denominator checks, outliers, and plausible range.
- Classification audit: documented method and `k`; class breaks are ordered; every valid observation is assigned exactly once; class counts sum to number of valid observations; no unexpected empty/duplicate classes; extrema are covered. Inspect near-break values and the exact interval convention.
- Visual audit: render and inspect actual figure; legend agrees with scheme/units, missing values visible, palette ordered correctly, geography not misleadingly distorted, no clipped features, and title/source/method are present.
- Reproducibility: save data vintage/source, formula, scheme, class breaks, palette, CRS, software versions, and output parameters. For comparative maps, verify identical breaks and color-to-range mapping.

Expected result: a map where each area is colored according to a documented, correctly calculated numeric value and transparent classification; readers can decode classes and distinguish missing data, while the analyst can reproduce and audit every step.

## Evidence and references

- GeoPandas, *Choropleth maps* and mapping guide: https://geopandas.org/en/stable/docs/user_guide/choropleth.html and https://geopandas.org/en/stable/docs/user_guide/mapping.html (plot API and supported mapclassify schemes).
- PySAL mapclassify manual/API: https://pysal.org/mapclassify/api.html and https://pysal.org/mapclassify/notebooks/06_api.html (classification methods, interval/count diagnostics).
- Axis Maps, *Choropleth Maps*: https://axismaps.com/guide/choropleth (normalization, sequential colors, natural-breaks caveats, comparability).
- CARTO, *5 cartographic tips for your Data Observatory maps*: https://carto.com/blog/cartography-data-extract-value (projection considerations for area maps).
