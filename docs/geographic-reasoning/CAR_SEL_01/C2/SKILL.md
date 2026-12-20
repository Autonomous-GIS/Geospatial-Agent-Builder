# Python choropleth mapping

## Purpose and scope

Use this skill to produce defensible, reproducible **polygon choropleths** from area-level data in Python, generally with GeoPandas, pandas, and matplotlib. It covers the consequential choices—measure, geography, join, classification, visual encoding, and validation—not a single map recipe. It assumes polygon boundaries and a table of observations are available or can be obtained; it does not assume any specific dataset, geography, audience, software version, CRS, denominator, or intended inference.

A choropleth shades enumeration areas according to an attached attribute. It describes an areal aggregate, not the location of every underlying person or event. It cannot establish causality or individual-level patterns. Different zoning systems or scales can produce different patterns (MAUP); aggregation can invite ecological fallacy. Cite the boundary vintage and aggregation unit, and make conclusions no stronger than the data allow.

## Geographic decision contract: areal comparison before choropleth technique

A choropleth is justified only if coloring **entire geographic units** represents the intended measurement and comparison. Begin by defining the phenomenon, population or exposure, area type and reference period. Ask whether viewers need total burden, relative prevalence, a meaningful benchmark, geographic inequality or a change over time. A statistic recorded for an administrative polygon is not an observation at every location inside it, and no map class proves that neighboring people experience the same condition.

Establish geographic comparability *before* the plotting package: verify that the table, boundary vintage, numerator, denominator and population universe describe the same places and period. Investigate whether big rural polygons or populous small urban polygons create visually deceptive emphasis. Treat boundary choice and aggregation scale as analytical assumptions (MAUP), not just preprocessing details. If point events, service routes or absolute counts are the real construct, consider a more truthful map form rather than forcing a choropleth.

Select classification based on **the inference the viewer should make**: a fixed meaningful threshold for evaluation against a standard; common class limits across comparable years for true change; relative quantiles only for within-map ordering; or a continuous scale when no defensible break exists. A visually dramatic classification is not an evidence criterion. Preserve rare extremes, zeros, suppressed values and uncertainty distinctly.

**Geographic decision record:** substantive question; areal measurement and support; source/boundary consistency; denominator and comparison target; reason for map form and class breaks; possible support/perception artifacts; and limits of inference.

## Choose the quantity before the colors

1. Define the question, variable, units, numerator, reference period, geographic support, and target audience. Confirm that the polygon and observation geographies refer to the same boundaries/vintage.
2. Decide whether the comparison is about **total burden** or **relative intensity/risk**. Raw counts can be appropriate for total workload, but often make populous or larger areas appear important simply because they contain more people or land. For comparisons across unequal populations/exposure, map a suitable rate, proportion, ratio, average, or density when its denominator matches the question. Do not invent a denominator. If only a total is available, label it as a count and explain the limitation; consider proportional symbols or a table as a complement.
3. Compute rates from compatible numerator/denominator definitions. Across time or aggregated geographies, sum numerators and denominators separately, then divide; do not generally average area rates. Handle zero, missing, suppressed, or very small denominators explicitly—these are not interchangeable with zero rates. A rate is not by itself statistical adjustment or evidence of causality.
4. Prefer choropleths for area-level rates, proportions, and other comparable normalized measures. For a total, ask whether the map's visual area emphasis misleads and whether a symbol map/table better answers the question.

## Geography, joins, and data checks

- Read and inspect the polygons and table before merging. Use a stable official identifier, not row order or names alone. Preserve leading zeros and document any key normalization. Check geographic vintage, key uniqueness, duplicates, null IDs, and plausible coverage.
- For one record per polygon, verify one-to-one cardinality; for repeated records, aggregate/disambiguate intentionally first. Join from the GeoDataFrame, normally with a left join so unmatched polygons remain auditable. Count both polygons without observations and table IDs without polygons. Never turn missing values into zero merely to make a map.
- Check geometry type, empty/invalid geometry, feature counts, and CRS. CRS metadata being present does not make the projection appropriate. Use `to_crs()` to transform coordinates; `set_crs()` only assigns metadata and must not be used as a substitute. Choose a projection appropriate for the region and purpose; an equal-area projection is often useful when area comparison matters. Do not calculate area/density in an unsuitable geographic CRS.
- Check numeric parsing and units, infinities, nulls, outliers, range plausibility, and whether every polygon has an intended value. Recompute several values manually from the original records. A valid-looking map cannot repair an invalid join or measure.

## Classification: select for the question

Class breaks are models of geographic difference, not merely display settings: first state which distinctions among places the question warrants, whether the variable has a meaningful reference threshold, and whether comparisons must be consistent over time. Then inspect a histogram, quantiles, unique values, ties, skew, and outliers to determine how each candidate classification may conceal or exaggerate geographic patterns. Select a method based on what comparisons should mean, not on whichever default produces the most striking map.

- **Quantiles**: roughly equal feature counts per class; useful for relative rank when ties and uneven numeric ranges are acceptable. Repeated values can make exact equal counts impossible or produce unintuitive boundaries.
- **Equal interval**: equal numeric widths; useful when equal-sized steps on the measurement scale are meaningful. Skew/outliers can leave most features in a few classes or some classes empty.
- **Natural breaks / Fisher–Jenks**: seeks clusters within this dataset; useful for exploring or emphasizing distributional groupings, but breaks are sample-specific and do not support straightforward comparisons to a separately classified map.
- **Standard deviation / diverging around a reference**: use only when deviations from a meaningful center are the question and the value/reference scale supports negative and positive departures.
- **User-defined/fixed thresholds**: use established policy, scientific, or operational cutoffs when these answer the question. For side-by-side years, regions, or audiences, keep common breaks, units, geography, and missing-data treatment unless the purpose is explicitly to compare relative rank within each map.

There is no universally correct class count. Keep the legend readable for its size and audience; inspect how bins divide the data, including empty bins, singleton classes, and tied boundary values. Publish actual break values and class counts, not just a method label. Test reasonable alternatives when the pattern matters. Do not let automatic breaks obscure an outlier or manufacture a simple narrative.

## Visual design and interpretation

- Use an ordered, perceptually clear **sequential** palette for low-to-high values; use a **diverging** palette only when there is a meaningful central reference. Check grayscale/color-vision accessibility and distinguishable adjacent classes. Avoid rainbow ramps for ordered quantities.
- Distinguish unknown/no-data from zero and from values excluded by suppression. Give missing polygons a visible neutral fill/hatch and a legend entry. Do not omit them silently.
- Use an explicit title, units, period, data source, geographic unit/vintage, and legend interval labels. Clarify whether breaks are inclusive/exclusive as relevant. Avoid excessive basemap detail, outlines, labels, or context that competes with the data.
- Choose map extent, projection, figure size, and context for the target region and output scale. Inspect the actual saved image at its expected display/print size. Avoid interpreting land area as population or treating polygon shading as uniform within the area.

## Python implementation pattern

This is a **template**, not a drop-in function: replace paths, IDs, fields, normalization, CRS, breaks, title, and output based on the data and question. Verify installed API/version behavior. `mapclassify` is required for GeoPandas `scheme=` classification in common workflows; check package availability. A fixed classification is preferable where maps must be compared.

```python
import geopandas as gpd
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Assumption: one row per area in both sources; identifiers are already
# standardized without losing significant leading zeros.
areas = gpd.read_file("areas.gpkg")
data = pd.read_csv("measure.csv", dtype={"area_id": "string"})
key, value = "area_id", "rate_per_1000"

assert areas.crs is not None
assert areas[key].notna().all() and data[key].notna().all()
assert areas[key].is_unique and data[key].is_unique
assert areas.geometry.notna().all() and (~areas.geometry.is_empty).all()

n_polygons = len(areas)
joined = areas.merge(
    data[[key, value]], on=key, how="left", validate="one_to_one",
    indicator=True,
)
assert len(joined) == n_polygons
print("Join status:\n", joined["_merge"].value_counts(dropna=False))
joined = joined.drop(columns="_merge")

joined[value] = pd.to_numeric(joined[value], errors="raise")
valid = joined[value].notna()
assert np.isfinite(joined.loc[valid, value]).all()
print("mapped units", int(valid.sum()), "missing", int((~valid).sum()))

# Optional: reproject only after choosing a suitable target CRS for the area.
# joined = joined.to_crs("...appropriate projected CRS...")

fig, ax = plt.subplots(figsize=(10, 8))
joined.plot(
    column=value,
    scheme="Quantiles",       # deliberate example only; compare alternatives
    classification_kwds={"k": 5},
    cmap="YlGnBu",
    edgecolor="white", linewidth=0.15,
    legend=True,
    legend_kwds={"loc": "upper left", "bbox_to_anchor": (1.02, 1)},
    missing_kwds={"color": "lightgrey", "edgecolor": "white",
                  "hatch": "///", "label": "No data"},
    ax=ax,
)
ax.set_title("Rate by area, 2024 (per 1,000 people)")
ax.set_axis_off()
fig.tight_layout()
fig.savefig("choropleth.png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("GeoPandas", gpd.__version__, "pandas", pd.__version__)
```

Adapt the numeric check to the field's actual dtype; for non-numeric strings, parse and validate explicitly. The example uses quantiles only to demonstrate API shape, not as an endorsement. If no classification dependency is available, calculate explicit breaks or plot a continuous color scale and label that choice honestly. For comparisons, save and reuse the same explicit break values. Check the installed GeoPandas documentation: plotting options and classification behavior can change between releases. If plotting with `scheme`, verify null handling and the resulting legend in the actual version.

### Geographic meaning and sensitivity check

For each substantive spatial conclusion, trace at least one high/low example back to the original count or estimate, denominator, population and geographic unit. Inspect anomalies near administrative boundaries, tiny-denominator units, large-area sparsely inhabited polygons, and locations with missing or suppressed data. Compare the map under a defensible alternative classification or scale where the conclusion depends on them. If the interpretation changes, disclose that the map's pattern is classification- or geography-dependent instead of choosing the most compelling appearance. Separate *observed areal variation* from statistical hotspots, causal explanations and conclusions about individuals.

## Verification checklist and expected outcomes

A correct result should have a documented measure and purpose; a join that preserves intended feature coverage; known missingness; explicit, interpretable class breaks; a legend in the field's units; visible geography with a suitable projection; and an image whose visual encoding matches the values.

Before delivery:

1. **Join**: compare input/output feature counts; assert key uniqueness/cardinality where appropriate; report unmatched IDs on both sides; inspect known IDs and geometry/CRS preservation.
2. **Values**: compare source and mapped totals/rates, ranges, null/zero counts, and several hand-computed examples. For rates, verify numerator/denominator and scale factor. Do not sum a rate as if it were a count.
3. **Classes**: compute/report breaks and counts independently or inspect the classifier; check all mapped polygons are assigned exactly once, nulls are not classified as zero, and class counts sum to valid observations. Verify ties and boundary inclusivity. Compare methods or common breaks where interpretation depends on them.
4. **Rendering**: open/inspect the saved image; verify correct extent, no missing polygons, no clipped features, visible no-data, ordered colors, readable title/legend/units, legible borders, and suitable contrast at final size. A successful `savefig` alone is not visual validation.
5. **Reproducibility**: record inputs and their source/license, field definitions, join/key logic, geography and CRS, transformation, normalization, classification and breaks, null policy, output path, and Python/package versions. Re-run the pipeline and compare counts, breaks, and outputs.

Common failures include mapping totals as rates (or vice versa), averaging rates without weights, joining on lossy IDs or wrong boundary vintages, duplicate-key row multiplication, silently losing the GeoDataFrame/CRS, treating unknown as zero, using per-map breaks for comparison, relying on hidden defaults, assuming a projected CRS is automatically appropriate, and making individual-level or causal claims from areal shading. If a needed denominator or metadata is unavailable, produce only a clearly labeled descriptive map that the available evidence supports, and state the remaining uncertainty.

## Evidence and implementation limits

This guidance draws on UCGIS GIS&T Body of Knowledge material on statistical mapping, official GeoPandas plotting and merge documentation, PySAL `mapclassify` project documentation, and ArcGIS Insights documentation for normalized choropleths. ArcGIS Insights is retired; it is cited for the general cartographic point, not as a current Python API. GeoPandas documentation encountered here is a development-version API page; installed versions may differ. The plotting template was executed in a synthetic four-polygon check with GeoPandas 1.2.0 and pandas 2.3.3: one missing observation remained distinct and the Quantiles scheme rendered. Pixel inspection identified a legend/map overlap with default placement; the revised template places the legend outside the axes, which was also rendered and visually inspected. This synthetic check does not validate real input data, all software versions, classification suitability, or geographic projection choices; validate those for each task.

## Decision rules and supporting evidence

### map-the-measure-not-just-the-count

When: The target field is an area-level count or total, or the user intends comparisons between units with unequal exposure/population/area.

Action: First identify what the numerator represents and the meaningful denominator for the question. Prefer a comparable rate/proportion/ratio/density when an appropriate denominator exists; use raw counts only when the objective is genuinely total burden or volume, and consider proportional symbols or a table alongside a choropleth. If denominator or definition is unknown, do not invent it: label the mapped measure literally and state the comparison limit.

Limits: A denominator can itself be misleading or unstable; rate normalization is not automatic causal/statistical correction. Suppress or flag rates with small denominators where relevant. Aggregated rates require summing valid numerators and denominators, not averaging unit rates indiscriminately.

Check: Confirm the numerator, denominator, units, population at risk, period, geography, and whether ratios are comparable; recompute one or more units by hand; compare count and normalized summaries where purpose is ambiguous.

Sources: [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/latest/create/choropleth-maps.htm), [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/latest/create/choropleth-maps.htm), [UCGIS GIS&T BoK | [CV-03-005] Statistical Mapping (Enumeration, Normalization, Classification)](https://gistbok-ltb.ucgis.org/current/print/concept/CV-03-005)

### auditable-one-to-one-geography-join

When: Joining an external table of measures to polygon features by geographic identifier.

Action: Normalize key representation only with documented rules (e.g., preserve leading zeros); validate uniqueness on both sides for a one-row-per-area dataset; join from the GeoDataFrame, retain a left join for coverage audit, and inspect unmatched and duplicate IDs before plotting. Confirm CRS metadata and geometry validity separately from key joins.

Limits: Some legitimate inputs have repeated observations per area, boundary vintages, or multiple polygons per unit; aggregate or disambiguate intentionally before enforcing one-to-one. Never drop unmatched polygons or records without documenting why.

Check: Assert expected key cardinality before and after join, compare polygon count before and after, count null join fields and unrepresented table IDs, check geometry column/type and CRS survive, and manually inspect a few known IDs against source records.

Sources: [Merging data — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/mergingdata.html)

### classification-is-a-question-specific-model

When: Choosing bins for a thematic map, especially with skewed values, outliers, repeated values, or multi-map comparison.

Action: Determine the geographic inference (relative rank within one system of areas, meaningful decision threshold, within-sample numeric variation, or change across comparable geographies) before selecting breaks. Ensure numerator/denominator, boundary support, population and time are comparable, then define whether the map should communicate ranked position, meaningful fixed thresholds, distributional clusters, or deviation from a reference. Use quantiles for relative rank when tied values/classes are acceptable; equal intervals for interpretable equal-width numeric ranges when distribution supports it; Jenks/Fisher-Jenks for within-sample clustering only when the distribution is the point and sample-specific breaks are acceptable; use policy/scientific thresholds when they exist. Inspect alternatives and publish actual break values and counts.

Limits: No method is neutral or universally best. Quantile breaks can split ties or result in uneven effective classes; equal intervals can leave classes empty under skew; natural-breaks methods are data dependent and unsuitable for unqualified comparison across years/regions. Use common fixed breaks for direct comparison. Avoid too many classes for the intended display; handle constant or tiny samples explicitly.

Check: Inspect histogram/quantiles and unique values; compute and record breaks, counts per class, min/max, and ties; test candidate schemes on the same sample; for comparison maps verify identical breaks, units, geography vintage, and treatment of missing values.

Sources: [mapclassify/README.md at main · pysal/mapclassify](https://github.com/pysal/mapclassify/blob/main/README.md), [mapclassify/README.md at main · pysal/mapclassify](https://github.com/pysal/mapclassify/blob/main/README.md)

### ordered-and-explicit-map-encoding

When: Rendering numeric choropleth values or presenting polygons with missing observations.

Action: Encode ordered numeric classes with a perceptually ordered sequential palette (diverging only around a meaningful center); use a distinct neutral hatch/color for unknown data and label it separately from zero. Give a legend with units, interval semantics and source/time; choose projection and extent for geography and purpose, using an equal-area projection when area comparison is central. Render and inspect at intended size.

Limits: Color schemes do not repair an invalid measure or bins. Projection choice depends on geographic extent and use; no one projection is suitable globally. Avoid claiming within-polygon uniformity or individual-level patterns; areal aggregation and zone choice can alter apparent patterns.

Check: Inspect the saved image at display scale for missing geometry, distinguishable zero/no-data, monotonic legend/color order, readable titles and units, boundary/extent integrity, and accessibility contrast; state the geographic aggregation unit and avoid person-level claims.

Sources: [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/latest/create/choropleth-maps.htm), [Create and use a choropleth map—ArcGIS Insights](https://doc.arcgis.com/en/insights/latest/create/choropleth-maps.htm)

### make-the-map-reproducible-and-auditable

When: Implementing a Python map for delivery, especially where class breaks, missing values, or joins affect the result.

Action: Keep the polygon table as the GeoDataFrame through attribute merges; create an explicit mapped field and explicit classification/legend parameters rather than relying on defaults; render to a saved figure and record software versions, source fields, units, date/geography vintage, join audit, CRS, classification method/breaks, missing-data treatment, and output path. Check the installed GeoPandas API because documentation versions change.

Limits: GeoPandas and mapclassify signatures/defaults may differ by version. Snippets are patterns, not guarantees; don't run classification on nulls or silently substitute zero. Static rendering may not reveal all invalid geometries or incorrect data definitions.

Check: Assert row and key invariants before/after merge, verify finite mapped values and expected missing count, compare classifier assignment counts to plotted units, inspect saved image, and ensure a reproducible run recreates the same values/breaks under captured versions.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoDataFrame.plot.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Released provisionally: the skill is primarily methodological guidance and has no passing executable run_checks suite or independently supplied reference suite.
- The GeoPandas plotting template was run only on synthetic four-polygon test data using GeoPandas 1.2.0 and pandas 2.3.3, with mapclassify installed; other library versions and real-data pipelines were not validated.
- Rendered synthetic images were inspected for class ordering, missing-data distinction, and legend placement, but no real-world map, projection choice, denominator, or task-specific classification was independently evaluated.
- Several sources are general cartographic documentation; ArcGIS Insights is retired and the inspected GeoPandas API page was development-versioned. Users must verify installed-version behavior and task-specific assumptions.
