# Python GIS skill: thematic map validation

## Purpose and boundaries

Use this skill to validate whether a thematic map faithfully encodes its declared source data and communicates the intended comparison. Work from the user's purpose and artifacts, not from one assumed workflow. Inputs may be a rendered map, a reproducible Python script/notebook, vector/raster datasets, project/style files, or only some of these. Common tools: pandas, GeoPandas, Shapely, PyProj, Rasterio, NumPy, Matplotlib; mapclassify is an optional GeoPandas classification dependency. Check the installed versions and actual interfaces before relying on version-sensitive behavior.

Validation can establish internal consistency, not that source data are true, current, unbiased, or fit for a policy decision. Without intent, source lineage, denominator definitions, map scale/output dimensions, or applicable standards, describe findings conditionally and label design judgments as warnings—not objective failures. Do not invent a missing schema or infer the map's purpose from appearance alone. This is not automatically a full accessibility, statistical, legal, or data-governance audit.

## Geographic-science validation: is the map's message defensible?

**A correctly rendered thematic map can still be geographically misleading.** Validate the scientific relationship between the source phenomenon, representation and inference before limiting the audit to Python outputs, legend consistency or projection settings.

Evaluate five questions, using supplied data where available:

1. **What does the observation represent in real space?** Identify whether values refer to residents, registered events, facilities, administrative counts, modeled rates or samples of a continuous process. Distinguish the event location from a reporting location, and area-level support from a precise point.
2. **Which geographic process or comparison is being proposed?** Check whether the mapped quantity describes prevalence, total burden, change, relative risk, local association or a policy target; these require different denominators, hypotheses and map forms. Do not infer causes from coincident patterns.
3. **Could the pattern be made by geography or data collection rather than the phenomenon?** Assess boundaries, MAUP, source and boundary vintages, uneven sampling/reporting, temporal coverage, small denominators, geocoding uncertainty and scale. Identify which potential distortions can actually be tested.
4. **Does the representation exaggerate or hide differences?** Examine underlying distributions and class-break cliffs, skew, area-size emphasis, small-feature visibility, projection distortion and palette perception. Ask whether adjacent units with almost identical numbers look categorically different.
5. **What evidence supports the map's final verbal claim?** A visually strong hotspot is not an inferential finding. Require a matching test, relevant denominator or independent evidence before certifying risk, statistical significance, behavioral explanation or causation.

Classify results as verified error, evidence-based warning, or unresolved unknown. An image alone can support a visual diagnosis but not establish source-data correctness. Include a *geographic interpretation verdict* separate from any software or rendering verdict.

## Start with the claim and evidence available

Ask or infer only what the artifact establishes: what variable is mapped, for whom, at what geography/time, and what comparison should the viewer make? Identify the mapped field and its units, aggregation, denominator, data vintage, boundary vintage, intended scale/output, CRS/projection, and classification. Separate:

- **Errors:** demonstrable mismatch, e.g. a wrong join, unexplained lost features, a legend inconsistent with breaks, or values outside a specified requirement.
- **Warnings:** plausible risks requiring context, e.g. a skewed distribution compressed by a continuous ramp, a count used where a rate may better answer the question, or a small unreadable legend.
- **Unknowns:** not verifiable from supplied files; state what evidence would resolve them.

If only a rendered image is supplied, visually inspect and report apparent issues; do not claim source-data or class-break validation. If code/data are supplied, trace the visual encoding back to source records and reproduce key transformations.

## Validation workflow: choose checks that answer a real risk

### 1. Trace data and spatial units

For vectors, inspect file/layer, row count, fields and types, IDs, nulls, duplicates, date/vintage, geometry type, missing/empty/invalid geometries, CRS and bounds. Confirm the aggregation geography matches the features and the intended audience/extent. Check identifier normalization explicitly (leading zeros, whitespace, type conversions, geographic codes). Compare boundary vintages; code equality does not guarantee geographic equivalence.

For an attribute join, decide the expected cardinality first. Usually each polygon has one statistics row (one-to-one or many-to-one, depending on source representation). Check duplicate IDs and unmatched keys on both sides before mapping. Preserve the GeoDataFrame geometry and compare pre/post counts; inspect a few mapped records against source rows. Never accept an accidental many-to-many join merely because the output renders.

```python
# Shapes are a GeoDataFrame; stats is a pandas DataFrame.
# Use the validate value matching the justified key relationship.
assert shapes["area_id"].notna().all()
assert stats["area_id"].notna().all()
assert not shapes["area_id"].duplicated().any()  # only if one row per area is expected
joined = shapes.merge(stats, on="area_id", how="left",
                      validate="one_to_one", indicator=True)
print(joined["_merge"].value_counts(dropna=False))
assert len(joined) == len(shapes)
# Investigate every left_only row; do not silently drop it or label it zero.
```

Use `validate="many_to_one"` only where duplicate geometry rows are intentional and each statistics key is unique. If source keys are not intended to be unique, resolve their grain/aggregation before merging. The merge indicator is a diagnostic, not proof the IDs or boundary vintage are semantically correct. An optional pure-Python key preflight helper is in [`join_audit.py`](join_audit.py). It reports duplicate/missing/unmatched IDs and checks a declared relationship; pass canonicalized, hashable IDs and convert all missing sentinels to Python `None` first. It does not perform a merge or verify key meaning; still use pandas/GeoPandas `merge(validate=...)` on the actual join.

For geometry, use `gdf.geometry.isna()`, `.is_empty`, `.is_valid`, and `.is_valid_reason()` when supported by the installed versions; otherwise use Shapely equivalents. Report counts and examples. Repair only when a defined downstream need justifies it; compare geometry counts, types, areas/bounds and changed features before/after. A validity fix is not proof the repaired shape is authoritative.

### 2. Validate CRS, spatial alignment, and measurement assumptions

Read `gdf.crs`, raster CRS/transform, bounds, coordinate units and area of use. Check layers intended for overlay/spatial join share a compatible CRS; transform rather than merely relabel coordinates. `set_crs()` assigns CRS metadata to coordinates already known to be in that CRS; `to_crs()` transforms coordinates. Do not guess a CRS based on a nice-looking plot. Check output bounds and overlay a known reference or control location where possible.

Choose projections for the purpose and extent: all flat projections distort some properties. Area-comparison choropleths often warrant an equal-area projection; distance/area computation requires a suitable projected/geodesic method and units, not merely any projected CRS. For broad/global extents, inspect dateline and projection behavior. An aesthetically familiar projection is not automatically analytically suitable.

For rasters inspect CRS, dimensions, transform, extent, band count, data type, units, NoData metadata and valid-data mask. Verify alignment before pixelwise comparison: same CRS, transform/grid, shape and resolution or explicit resampling. Resampling changes values; nearest-neighbor generally preserves class labels, while continuous variables require a method chosen for their meaning. Check values and mask before/after warp or crop. A pixel value that resembles a NoData sentinel may still be valid; use the dataset mask and metadata rather than guessing.

### 3. Validate meaning, aggregation and numeric transformations

Confirm field meaning, numerator/denominator, units, reference period, geography and whether the mapped values are counts, rates, proportions, indices, ranks or categories. Recompute a sample from source records and check arithmetic, units, denominator zero/missingness, rounding, filters and aggregation. Distinguish zero from missing, suppressed, not applicable and outside coverage. Never replace NA/NoData with zero absent domain justification.

A choropleth colors areas and therefore emphasizes the pattern by area, not necessarily where most people/events are. When areas have different populations/size and the question concerns relative prevalence or risk, a rate/proportion/other well-chosen normalized measure is generally more suitable than raw totals. A count may still be correct if totals are the actual question; consider symbols or another encoding. Rates with small denominators can be unstable; normalization alone does not solve uncertainty or prove significance.

### 4. Validate classification and visual encoding

Select representation from variable type and intended comparison:

- **Nominal categories:** distinct qualitative hues/symbols, not an ordered sequential ramp unless there is a meaningful order.
- **Ordinal categories:** ordered, perceptually ordered encoding; retain the declared category order.
- **Continuous numeric value:** continuous sequential ramp when magnitude increases in one direction; diverging ramp when there is a meaningful central reference and deviations on both sides matter. Choose a color ramp whose visual order matches value order.
- **Rates/counts:** assess whether the map is a choropleth or whether proportional symbols/dot methods would better answer the question.

For classes, report method, number of bins, exact boundaries, inclusivity convention, class counts and treatment of ties/outliers. Quantiles distribute approximately equal feature counts, not equal value ranges; equal intervals preserve equal numeric intervals; natural-breaks classifications are data-dependent. No method is universally best. Compare alternatives only when they answer the map's purpose; do not optimize a method just to make a desired spatial pattern appear. For comparisons across time/places use common class breaks and a common scale unless the explicit purpose is within-map ranking; separate natural-breaks/quantile fits can make colors mean different values.

Check the legend against actual data ranges, units, class edges, ramp direction, missing-value symbol and labels. Values clipped at a fixed `vmin`/`vmax` or bins must be stated and distinguishable. Missing/no coverage should have a deliberate visual treatment, not silently share a meaningful low-value color. Inspect outliers and class sizes: one extreme may flatten a continuous ramp; many ties can yield repeated or empty class ranges. Any such issue is context-dependent; test actual values and legend.

GeoPandas sketch (check current installed API and optional `mapclassify` availability):

```python
# `column` contains the intended numeric measure; inspect NaNs first.
ax = joined.plot(column="rate", scheme="Quantiles", k=5,
                 cmap="YlOrRd", legend=True,
                 missing_kwds={"color": "lightgrey", "label": "No data"})
```

For auditability, separately record/recompute breaks (for example with mapclassify where installed), then compare the exact resulting edges and class membership to the plotted legend. Do not assume calling `.plot()` alone exposes or verifies the classification. GeoPandas' default numeric mapping may be continuous; using a classification scheme requires the optional `mapclassify` dependency.

### Diagnose cartographic distortions as scientific risks

If geographic patterns change substantially with a reasonable classification or normalization, report *which spatial conclusion changes* and why. A smooth color ramp can compress most observations under severe skew; discrete bins can create abrupt visual contrasts for marginal numerical differences; larger polygons can dominate an observer's impression even when population is concentrated in smaller ones. Test the actual value distribution against the figure and, where appropriate, one alternate representation or consistent comparative scale. Do not "repair" discrepancies by clipping inconvenient values without disclosure. Distinguish visibility corrections (insets, labels, color access) from changes to the mapped measurement (rate, support, aggregation, breaks).

### 5. Inspect communication and rendered output

Render the final artifact at its intended display/print size and inspect pixels/appearance, not only plotting code. Verify: title and subtitle specify variable, place, time and units; legend is legible and consistent; color direction and category order are intuitive or explicitly labeled; boundaries do not overwhelm fills; labels, scale/context and geographic extent support orientation; projection does not mislead for the stated purpose; north arrow/scale bar are used only when meaningful; source, date, caveats and missing-data note are visible where appropriate. Check color distinction in grayscale or common color-vision simulation if accessibility is relevant, but do not claim full accessibility from one check. Ensure inset, ocean/background, basemap, labels and overlays do not imply unsupported data.

Use a second renderer/reviewer or compare a table/class map against the image when stakes justify it. Distinguish objective checks (legend edge mismatch) from aesthetic preferences. A map can be technically valid yet confusing; name the affected audience/task and recommend the smallest useful fix.

### Geographic evidence and recovery record

For consequential findings, document the suspected geographic distortion, its plausible causes, the evidence examined, and the smallest justified correction. Typical tests include source-to-map ID tracing, denominator recalculation for extreme rates, comparison of boundary vintages, mapping missing/low-quality records, and fixed-break re-rendering of comparable periods. If a source cannot support the intended geographic inference, recommend narrowing the claim or replacing the map type—not just making the legend look better. State which geographic validity questions remain unassessed because source data, methods, or observation metadata were unavailable.

### 6. Reproduce and report

Record input paths/identifiers and vintages, selected fields, join keys/cardinality, data filters/aggregations, CRS transformations, NoData handling, classification method and exact breaks, color ramp, rendering size, software/library versions, warnings, and any edits/repairs. Make the validation rerunnable where feasible. For nondeterministic or data-dependent methods, pin parameters and compare saved outputs rather than relying on defaults.

Report findings with: severity (error/warning/unknown), artifact/layer/field, observed evidence and expected behavior, likely consequence, recommended action, and a concrete verification step. Include quantitative diagnostics (counts, unmatched IDs, invalid geometries, null percentages, class counts, raster mask counts) rather than vague impressions. State what could not be verified and what additional metadata/input would resolve it. Do not certify truth or suitability beyond evidence.

## Python checks and expected outcomes

- Join audit: expected unchanged geometry-row count, valid expected cardinality, no unexplained unmatched IDs; any exception is reviewed, not suppressed.
- CRS audit: explicit non-null CRS and plausible extent/units; transforms yield expected target CRS and bounds, not just coordinate-looking numbers.
- Attribute audit: mapped value equals independently recomputed/source value for sample and, where feasible, all records; null and zero counts are accounted for.
- Geometry audit: report invalid/empty counts and impact; if repair is applied, compare before/after and retain source originals.
- Raster audit: compare mask/NoData counts and georeferencing before/after operations; pixel alignment and resampling are explicit.
- Classification audit: reproducible breakpoints, complete assignment of valid values, expected tie/boundary behavior, legend agreement and explicit missing class.
- Visual audit: rendered image at use size is legible and conveys stated comparison; visual review complements, never replaces, source/data checks.

## Source and implementation notes

This guidance uses the GeoPandas stable user guides for merges, choropleth classification and CRS behavior; Rasterio's nodata-mask documentation; and Esri ArcGIS Insights' classification/choropleth guidance. These document software behavior and cartographic cautions, not universal standards. Version-sensitive details should be checked against the installed release. Numerical tolerances, design limits and statistical methods must be supplied or justified for the use case rather than invented.

## Decision rules and supporting evidence

### join_and_crs_audit

When: A thematic layer combines geometries with tabular attributes, or any result depends on geometry coordinates/CRS.

Action: Inspect identifier uniqueness/cardinality and key type/format on both sides before joining; retain the geometry-first GeoDataFrame merge pattern, compare pre/post feature and matched/unmatched-key counts, and manually trace sample IDs and mapped values. Inspect CRS metadata, bounds, units and area of use; use set_crs only when coordinates' actual CRS is independently known, and to_crs to transform. Treat invalid, empty, missing, duplicate or unexpected geometry as findings rather than silently repairing.

Limits: A successful merge and a plausible-looking map do not establish correct boundary vintage or source truth. Geometry repair can alter boundaries and must be separately justified and verified. Projection suitability depends on extent and intended measurement/visual objective.

Check: Assert expected one-to-one or many-to-one key relationship; compare input/output row counts and coverage, inspect anti-joins, check key values/types and selected records, run geometry empty/valid checks and confirm CRS/bounds against source metadata. Verify reprojection by checking CRS and plausible transformed bounds; don't rely on assigning a CRS to make coordinates look plausible.

Sources: [https://geopandas.org/en/stable/docs/user_guide/mergingdata.html](https://geopandas.org/en/stable/docs/user_guide/mergingdata.html), [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html), [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### thematic_method_audit

When: Choosing or auditing the variable-to-symbol mapping for a thematic map, especially choropleths or raster class displays.

Action: Determine variable semantics (nominal, ordinal, continuous), map question, aggregation units and denominator. Use choropleth color for comparable rates/proportions or another justified normalized value; do not substitute raw counts when area/population differences mean they answer a different question. Review classification and exact breaks: quantiles put equal numbers of features in bins; equal intervals preserve numeric intervals; natural breaks emphasize patterns within the data and may not support comparing independently classified maps. Use fixed shared breaks when cross-map comparison is intended. Explicitly account for nulls, NoData, zero, negative and outlier values; never convert NoData to zero without domain justification.

Limits: No classification method is universally best. Normalizing by a denominator can itself be unstable for small populations and does not establish statistical significance; consider uncertainty/suppression when relevant. Correct denominator, aggregation and class semantics must come from domain metadata and map purpose.

Check: Recompute numerator/denominator rates from source data for representative units; inspect denominator validity and units; reproduce class breaks with recorded method/version; count features per class; compare every break to legend labels; test values at each break and just above/below; compare with shared breaks where comparison is intended.

Sources: [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/2023.2/create/choropleth-maps.htm), [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/2023.2/create/choropleth-maps.htm), [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/2023.2/create/choropleth-maps.htm), [https://geopandas.org/en/stable/docs/user_guide/choropleth.html](https://geopandas.org/en/stable/docs/user_guide/choropleth.html)

### rendered_map_communication

When: A rendered map, GIS style, legend, CRS choice or color/symbol encoding is being judged for a stated audience, comparison or output size.

Action: Trace visual choices to variable type and purpose. Check ordered/discrete encoding, meaningful reference for diverging ramps, class and legend agreement, direction/units/missing-value distinctions, title/context/source, and legibility at intended output size. Check whether projection distortion and area emphasis fit the map's objective. Classify matters as demonstrable mismatch versus context-dependent design warning; inspect the actual rendered output rather than infer appearance from code alone.

Limits: Aesthetic preferences are not universal rules. Without declared audience, scale, standards and purpose, report conditional risks, not categorical design failures. A rendered map cannot establish data provenance or numerical correctness.

Check: Render to the intended physical/display size and inspect the image. Independently compare legend labels/edges and color ordering to the computed map values; assess title, units, place/time, missing-data encoding and readability. For consequential or disputed issues, ask a second reviewer or inspect an alternate rendering and report the disagreement/assumption.

Sources: [https://geopandas.org/en/stable/docs/user_guide/choropleth.html](https://geopandas.org/en/stable/docs/user_guide/choropleth.html), [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/2023.2/create/choropleth-maps.htm)

### reproducible_validation

When: A validation conclusion depends on preprocessing, software defaults, raster validity masks, classification, rendering, or repair steps.

Action: Record source identifiers/vintages, code/parameters, expected join cardinality, CRS/transform, nodata handling, classification method and exact breaks, render settings, library versions and warnings. Keep evidence separate from assumptions and subjective judgments. Independently recalculate critical values and rerun key checks; compare relevant counts/class memberships and inspect the produced artifact. Where dependency/version behavior matters, inspect installed versions and test a small representative case rather than copying a current online API signature blindly.

Limits: Reproducibility of processing does not prove source truth or methodological validity. Rendered pixels can differ across backends/fonts and may require visual inspection; record environment and compare within a justified tolerance rather than demand byte-identical outputs without need.

Check: Rerun key data and class calculations in the recorded environment; assert expected input/output counts, unmatched and null counts, CRS/grid metadata, breaks, feature/pixel class assignment and representative values. Save and inspect the resulting map and note software versions. Re-run after edits and refresh findings if outputs or inputs change.

Sources: [https://geopandas.org/en/stable/docs/user_guide/choropleth.html](https://geopandas.org/en/stable/docs/user_guide/choropleth.html), [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html), [https://rasterio.readthedocs.io/en/stable/topics/masks.html](https://rasterio.readthedocs.io/en/stable/topics/masks.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The helper is a narrow pure-Python join-key diagnostic, not a full GIS validation engine; it expects canonicalized, hashable IDs and Python None for missing values.
- The helper's checks are self-authored and tested; no independently supplied cases or unseen-task evaluation were available.
- Cartographic design guidance remains purpose-, audience-, scale- and jurisdiction-dependent; this package does not certify data truth, statistical validity, accessibility, or regulatory compliance.
- Examples and APIs must be checked against the actual installed GeoPandas, Rasterio, Shapely, mapclassify and plotting backend versions.
