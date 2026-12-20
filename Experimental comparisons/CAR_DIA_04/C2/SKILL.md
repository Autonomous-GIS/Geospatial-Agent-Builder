# Python GIS Agent Skill: Choropleth Mapping

## Mission
Create accurate, interpretable choropleth maps in Python; explain choices and verify both the data transformation and rendered map. Use a choropleth for a numeric value or rate associated with each areal unit—not for point/line phenomena or raw totals whose magnitude mainly reflects the size of the population/area at risk. If counts are the substantive quantity, consider proportional symbols or a companion map instead.

## Geographic reasoning before choosing a choropleth

**Begin with the geography of the phenomenon rather than the mechanics of filling polygons.** A choropleth assigns one value to an entire areal unit; that value is an aggregate or estimate for the unit, not a measurement everywhere inside it. Before writing plotting code:

1. **Identify the geographic claim.** Determine whether the user wants relative prevalence, total burden, spatial inequality, change, or a comparison against a meaningful benchmark. Specify the underlying population or process and whether the source units are administrative, statistical, ecological or other areas.
2. **Define the observation and denominator.** Ask what was counted, how it was observed, at what date, and what population, area, exposure or opportunity makes comparisons meaningful. Do not turn an unnormalized count into a geographic rate by relabeling it. If the true objective is total workload, retain counts and reconsider the visual encoding.
3. **Assess support and boundaries.** Check source and geometry vintages, unequal area/population, sampling/reporting gaps and the modifiable areal unit problem (MAUP). Examine what aggregation may conceal within large or heterogeneous units and which contrasts could be artifacts of the zoning system.
4. **Form geographic expectations and alternatives.** A very dark small tract, a sudden border discontinuity or an apparent regional hotspot could reflect actual conditions, an unstable denominator, missing coverage, a join mismatch, a change in boundaries or arbitrary class breaks. Keep these explanations distinct until evidence resolves them.
5. **Select representation to fit meaning.** Choose a choropleth for a defensible unit-level standardized measure; symbols or other maps for totals/individual sites; consistent scales for cross-place or temporal comparison. Choose breaks and colors after inspecting the distribution and the comparison task, not because a dramatic pattern is desired.

**Record before rendering:** observed phenomenon and geography, mapped unit, measure and denominator, source period, boundary vintage, expected spatial limitations, and why the chosen map type answers the question.

## Core concepts and choices
- **Enumeration unit:** polygon (census tract, district, etc.) to which one observation is attached. Preserve its identifier and geometry through joins. Map the value *for the unit*, not a precise within-polygon location; avoid implying uniformity at finer scales (ecological fallacy / MAUP).
- **Counts vs standardized measures:** raw counts often confound amount with population/exposure. When the question concerns prevalence/risk, calculate an appropriate rate, proportion, density, or per-capita measure from a meaningful denominator. Check denominator validity (zero, negative, missing), time period, units, and whether crude rates need age adjustment or uncertainty treatment. Small denominators can make rates unstable; flag, pool, smooth, or map uncertainty only with defensible methods—do not hide instability with class breaks.
- **Classification:** turns a continuous variable into color bands and necessarily loses within-class distinctions. The same data can produce very different patterns under different breaks. Choose by analytical purpose and distribution; show exact boundary values in the legend.
  - `EqualInterval`: same numeric width; straightforward magnitudes, but skew/outliers may put nearly all units in one class.
  - `Quantiles`: roughly equal number of units per class; useful for rank/relative differentiation, but unequal value ranges and ties can produce awkward/repeated breaks. Does not mean equal population or equal-area coverage.
  - `NaturalBreaks` / Fisher–Jenks: group observed values to reduce within-class variation; often useful for a single skewed distribution, but data-specific, less comparable across maps, and can be computationally expensive.
  - `StdMean`: classes relative to mean/standard deviation; use only when deviations from mean are meaningful and distribution supports interpretation.
  - `UserDefined` / policy thresholds: use for established standards, targets, or meaningful thresholds; document why and ensure every value is covered.
  - **Unclassed/continuous:** use a continuous ramp when fine value differentiation is the goal and the rendered ramp can genuinely distinguish values. Do not imply every value is perceptually unique; finite display colors and human perception limit this.
  - Usually use a modest number of classes (often 4–7 as a practical starting point, not a law). Inspect the actual class counts and ranges rather than picking a scheme by habit. For time/region comparisons, use shared fixed breaks and a shared color normalization; independently recomputed quantiles/Jenks can make unlike values look alike.
- **Color:** sequential light-to-dark for ordered low-to-high values; diverging with a clear meaningful midpoint (e.g. zero or target) for values on both sides of a reference; qualitative palettes for nominal categories only. Use perceptually ordered, color-vision-accessible palettes; avoid rainbow for ordered data. Ensure legend order/direction agrees with the map. Distinguish missing/no-data from low values, and distinguish zero from missing.
- **Map context:** title, variable/time period, unit, denominator/rate scale, source, classification method and breaks, legend, and missing-data note. Avoid excessive boundaries that overwhelm the thematic fill. Geographic CRS is not needed merely to assign polygon colors, but choose an appropriate projected CRS for metric area/distance operations and an appropriate display CRS for layout. Never calculate area-based density in degrees.

## Reliable workflow
1. **Clarify the map question and audience.** Decide which units/time period, quantity vs rate, comparisons, and thresholds matter. Consider whether a choropleth is the right map type.
2. **Inspect inputs.** Read with GeoPandas; verify geometry type/CRS, identifiers, duplicate keys, nulls, numeric dtype, units, extent, and temporal coverage. Check feature count before/after joins; validate join cardinality and unmatched records. Repair invalid geometries only when needed and document it; do not silently drop features.
3. **Prepare the mapped variable.** Use an appropriate denominator and scale; retain true zero values. Convert invalid or unavailable observations to missing, not zero. Count/report missing, nonfinite, zero-denominator, negative, and excluded records. Check extreme values and plausible ranges; do not clip winsorize or remove outliers just to improve appearance.
4. **Choose classification and palette based on purpose/distribution.** Examine summary statistics, quantiles, histogram, skew, and candidate class counts/ranges. Compare plausible alternatives when breaks materially change the story. For comparisons use fixed shared breaks and consistent palette/normalization. Explicitly document `k`, method, and bins.
5. **Render and annotate.** Set figure size/aspect, legend label/format, title, source, units, and missing style. Use consistent boundary styling and a suitable extent. Save at an appropriate resolution; validate the saved output, not just the plotting call.
6. **Verify.** Reconcile every polygon to its source record; compare map feature count to input; verify class assignments include every valid value exactly once and no missing values; check bins are ordered, cover observed min/max, and labels are truthful. Inspect class counts and map visually for unexpected uniformity, reversed ramp, accidental missing-value coloring, clipping, or join/CRS/extent artifacts. Confirm data and legend are legible, accessible, and comparable as intended. Re-run key calculations independently where practical.

## Python implementation pattern
```python
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt

# gdf = gpd.read_file("areas.gpkg")
# data = pandas DataFrame keyed by an area ID. Validate key uniqueness first.
gdf = gdf.merge(data, on="area_id", how="left", validate="one_to_one")
assert len(gdf) == len(data)  # adapt if data intentionally covers only a subset

# Example rate. Keep denominator problems visible as NaN, never silently zero.
den = gdf["population"]
gdf["rate_per_1000"] = np.where(den > 0, gdf["events"] / den * 1000, np.nan)

value = "rate_per_1000"
vals = gdf[value].to_numpy(dtype=float)
valid = np.isfinite(vals)
print("features:", len(gdf), "valid:", int(valid.sum()), "missing/nonfinite:", int((~valid).sum()))
if not valid.any():
    raise ValueError("No finite observations to map")

fig, ax = plt.subplots(figsize=(10, 8))
gdf.plot(
    column=value, ax=ax, scheme="Quantiles", k=5, cmap="YlOrRd",
    legend=True, edgecolor="white", linewidth=0.25,
    missing_kwds={"color": "lightgrey", "edgecolor": "white", "hatch": "///", "label": "No data"},
    legend_kwds={"label": "Events per 1,000 residents", "fmt": "{:.1f}"},
)
ax.set_title("Event rate by area, 2024\nQuantiles (5 classes)")
ax.set_axis_off()
fig.text(0.01, 0.01, "Source: ... | Denominator: population | Missing areas shown hatched", fontsize=8)
fig.savefig("choropleth.png", dpi=300, bbox_inches="tight")
```
Install `mapclassify` for `scheme` support (`python -m pip install mapclassify`). For reproducible explicit bins, fit a `mapclassify` classifier to the finite values, retain its `bins`/labels, and use those same breaks in every comparison; independently inspect bins and counts. Check installed GeoPandas/mapclassify versions because plotting/legend keyword support can vary. If using `GeoDataFrame.explore` for an interactive map, verify its classifier, missing-data style, attribution for basemap tiles, and rendered output separately.

## Assumptions and caveats
- A polygon value is meaningful as a summary for that unit; it is not an assertion that the value is spatially uniform within it.
- Rates are meaningful only if numerator and denominator populations, time periods, definitions, and geography align. Ratios of aggregated counts may differ from averages of local rates.
- Classification is a cartographic decision, not a statistical test or evidence of significant spatial clusters. Color classes do not establish causality or significance.
- Missing, suppressed, not applicable, and true zero may have distinct meanings. Encode and explain them separately.
- Natural-break and quantile classes are dataset-specific; class changes between maps can reflect recalculation rather than real-world change.

## Diagnose misleading geographic patterns before restyling

When an apparent cluster, gap or extreme appears, first compare source values and spatial units against the rendered pattern. If the map makes a low-population area appear unusually high, recompute its numerator/denominator and examine count uncertainty before changing classification. If neighboring polygons have markedly different colors for nearly equal values, inspect actual class thresholds and compare an unclassed or alternative defensible scale. If a sharp shift follows an administrative border, check data definitions, boundary vintages, unrepresented cross-border relationships and coverage before interpreting it as a real process.

If many large polygons dominate what readers notice, check area-size perception and consider a supplementary population-aware summary or proportional symbol view. If a tiny urban area is hard to see, use a legitimate inset or annotation instead of changing its underlying number. Diagnose zeros, missing/suppressed values and outliers separately. **Do not delete data, change classifications to manufacture a hotspot or claim a statistical cluster from color contrast.** Record which geographical and visual hypotheses were checked and which remain uncertain.

## Frequent failures and remedies
- **Mapping raw totals as intensity:** use a defensible standardized measure or symbols, depending on the question.
- **Bad join or changed row order:** use explicit keys, validate join cardinality, inspect unmatched/duplicated IDs and counts, and avoid positional joins.
- **Missing/invalid values coerced to zero:** preserve missingness and show it distinctly.
- **Zero/negative denominator or invalid rate:** mask/report and investigate; never divide blindly.
- **Class breaks chosen for visual drama:** explain rationale, inspect alternate schemes, report breaks/counts, and use fixed breaks for comparisons.
- **Too many classes / unclear legend:** simplify; format labels with units and readable bounds.
- **Misleading palette or reversed scale:** use ordered palette semantics, test grayscale/color-vision accessibility, verify low/high colors visually.
- **Misleading comparison across years/regions:** use the same units, denominator definition, breaks, and colors; annotate any unavoidable differences.
- **CRS/geometry/layout mistakes:** inspect CRS and bounds; reproject only as appropriate; validate geometry, aspect, extent, clipping, and output file.
- **Overstated interpretation:** state spatial aggregation limits and rate uncertainty; do not infer within-area distributions or significance from color alone.

## Geographic interpretation acceptance check

The final map must say what the areal measurement describes and what it cannot show: no claim about individual residents or subpolygon variation follows from an area rate alone. Provide a brief interpretation based on actual high/low values, their geographic support, and the most relevant possible biases (population/exposure, boundaries, reporting and scale). Where a reported conclusion depends on class breaks or area aggregation, show or describe at least one defensible sensitivity check. Reconcile source and mapped features, confirm unit and time compatibility, then inspect the exported figure at its intended size.

## Expected output
A map where each valid area is assigned the intended value and class; no-data is unmistakable; legend labels, units, method and breaks match actual assignments; source and time period are clear; and a reproducible workflow reports key exclusions and validation checks.

## Evidence and references
- GeoPandas User Guide, “Choropleth maps” / “Mapping and plotting tools”: https://geopandas.org/en/stable/docs/user_guide/choropleth.html (classification schemes and missing-value styling).
- mapclassify API and overview: https://pysal.org/mapclassify/api.html and https://pysal.org/mapclassify/notebooks/06_api.html.
- Pasławski, Korycka-Skorupa, Nowacki & Opach (2012), “Choropleth maps and diagram maps in atlas of cartographic presentation methods,” https://doi.org/10.2478/v10288-012-0022-5 (class methods, skew, effects on map interpretation).
- Schiewe (2019), “Empirical Studies on the Visual Perception of Spatial Patterns in Choropleth Maps,” https://doi.org/10.1007/s42489-019-00026-y (perceptual tasks and area/classification biases).
- Juergens (2020), “Trustworthy COVID-19 Mapping: Geo-spatial Data Literacy Aspects of Choropleth Maps,” https://doi.org/10.1007/s42489-020-00057-w.
- Kelly (2017), “Review of Unclassed Choropleth Mapping,” https://doi.org/10.14714/cp86.1424 (classification and limits of unclassed ramps).
