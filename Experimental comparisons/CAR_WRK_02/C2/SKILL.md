# Python GIS comparative map design

## Purpose and scope

Use this skill to design and check comparative thematic maps from vector, raster, or spatially referenced tabular data: maps comparing places, periods, categories, or scenarios. The objective is a fair visual comparison, not merely a successful plot. First establish what the reader should compare; then check whether the source data support that comparison. No input schema, audience, output medium, CRS, or package versions are assumed. Common tools include GeoPandas, Shapely, pyproj, Rasterio, NumPy, Matplotlib, and optionally mapclassify; use the stack already installed and verify its versions/signatures.

This guidance does not validate the underlying study design, causal claims, geocoding, or source data. If the comparison target or measure is unclear, state a bounded assumption and surface it rather than silently choosing one.

## Geographic comparison is the scientific decision

A comparative map can only support a geographic claim if the compared observations represent comparable **places, populations, processes and times**. Before choosing synchronized color scales or small multiples, state what changed or differs in the real world: a stable population's rate, a phenomenon's spatial extent, a shifting service catchment, or measured conditions across distinct regions.

Start by examining where each datum actually applies. A census tract whose boundary changed between releases cannot be compared as though it were the same territory; a monitoring network with stations added over time is not a fixed-area regional trend; and a relative rate can shift because the denominator changed rather than the event process. Establish the reference geography and vintage, measurement definition, numerator and denominator, data collection support, dates and missingness. When these cannot be harmonized without unsupported spatial allocation, offer side-by-side descriptive maps with explicit noncomparability rather than an apparent change map.

**Derive the display from the inferential comparison:** shared breaks and extents are appropriate only after valid measure equivalence; quantile breaks independently computed for each panel show within-period rank but cannot quantify a common magnitude. A difference surface requires compatible pixel support and units, while change in extensive totals may require stable geography and exposure denominators. Do not choose an appealing scale that masks scientifically important shifts.

**Decision record:** geographic question, comparison units and time, boundary/support match, quantity and denominators, permissible spatial transfer, source incompleteness, appropriate encoding, and possible non-process explanations for apparent change.

## Decision sequence

### 1. Decide what the map is meant to compare

Write the question in one sentence: levels by place, changes between dates, overlap, relative rank, or spatial pattern? Then choose a form that answers it:

- **Aligned small multiples** show levels or distributions at several times/categories while retaining context. Keep panel order, geography, extent, orientation, projection, and encoding consistent when direct comparison matters.
- **Difference/change map** emphasizes the change itself and avoids requiring readers to subtract two panels. Use signed difference with a meaningful zero and diverging colors for absolute change; use percent/rate change only when its denominator and interval are meaningful. Zero baselines, near-zero denominators, unequal intervals, and noise can make percentages undefined or misleading. A change map hides the original levels, so pair it with context when needed.
- **Overlay** is appropriate when overlap/intersection is the subject. Manage occlusion with outlines, transparency, displacement, or separate panels; do not mistake clutter for evidence of co-location.
- For dense point data, consider density/aggregation or facets; for areal data, choropleths show the value assigned to each unit, not within-unit variation. If within-polygon location matters, use finer support or a defensible dasymetric/point-based representation.

Do not treat zero, missing, not applicable, and suppressed values as interchangeable. Put missingness in a distinct style/legend entry or explain exclusions. If the available variables do not make the intended comparison valid, report that limitation and offer a safer alternative.

### 2. Establish comparability before styling

Inspect metadata and records, not just the plot: variable definition, units, numerator/denominator, dates and interval, population or exposure definition, geographic boundaries/IDs, resolution and support, coverage, nulls, geometry validity, raster transform/nodata, and any joins or resampling. Confirm whether comparisons use identical geographies or changed boundaries. Harmonize definitions and support where defensible; otherwise disclose mismatch or avoid direct comparison. A spatial join or table merge needs key/row-count and unmatched-record checks; never assume row order identifies the same places.

For choropleths, raw counts usually confound magnitude with population or area. When the question is relative intensity, choose a meaningful rate, percentage, or density with the relevant denominator (not automatically population). Retain numerator and denominator, inspect zero/small denominators, and communicate uncertainty where it matters. A rate can be unstable for small populations; standardization is a substantive choice, not a cosmetic operation. Derived change requires consistent definitions, units, dates, and geographic support.

**Raster inputs:** verify CRS, affine transform, dimensions, pixel size, nodata/mask, units, and resampling history. Align grids before pixelwise comparison; choose resampling appropriate to the variable (categorical labels should not be interpolated like continuous measurements). Verify overlap and valid-cell counts; do not compare misregistered pixels.

### 3. Choose CRS, extent, and scale for the comparison

A coordinate reference system is not just metadata: projection choice distorts spatial properties. Choose a projection appropriate to the area and property relevant to the map (area, shape, distance, direction), and use a common display CRS for panels that depict the same geography. GeoPandas `to_crs(...)` transforms coordinates; `set_crs(...)` assigns CRS metadata. Never use `set_crs` to make coordinates line up unless correcting a verified missing or wrong CRS label. A shared CRS cannot remove distortion; global, polar, cross-dateline, or very large geometries may require a projection-specific strategy.

When geographic comparison is direct, use the same map extent and orientation. For maps of different regions where shape/area comparison matters, use a projection that preserves the property and make scale/extent differences explicit; a common CRS alone does not make apparent sizes comparable. Check axis aspect and clipping, not just CRS strings.

### 4. Choose a defensible visual encoding

Map data type to visual variable:

- Ordered continuous quantities: sequential light-to-dark ramp with a clear low-to-high direction.
- Signed change around a meaningful reference (often zero): diverging ramp centered at that reference, with symmetric limits only when symmetry is substantively appropriate.
- Nominal categories: qualitative hues; do not imply numeric order.
- Ordered categories: ordered lightness or a clearly ordered ramp.
- Counts by discrete class: use a classed legend; continuous colorbars imply a continuous mapping.

Use a shared scale / shared class breaks and legend when panels compare the same quantity in the same units and readers should compare magnitudes. Compute one set of breaks from the pooled comparable data or use a justified fixed reference. If panels answer separate within-panel pattern questions, panel-specific classification may reveal local structure, but label that choice and do not invite absolute comparison. Quantiles equalize counts per bin, not value ranges; natural-break schemes are data-dependent. Classification choices can change the apparent pattern, so inspect distributions, outliers, class membership and break values before deciding. Do not choose a classifier solely because it produces an attractive map.

Avoid rainbow ramps for ordered data, unlabelled clipped ranges, and palettes whose meaning reverses between panels. Use accessible palettes, sufficient luminance contrast and boundary visibility; test grayscale/color-vision simulations where the audience or medium warrants it. Preserve a distinct neutral style for no data. Titles, units, date/period, legend labels and notes must name the actual measure and transformations. Keep basemap/reference layers subdued so they do not compete with thematic data.

### 5. Implement reproducibly in Python

Prefer explicit data preparation followed by plotting. Keep the harmonized table/arrays, plot limits/breaks, CRS, and selected styles in named variables so every panel uses the same decisions. Example patterns (adapt to the installed library versions; these are implementation sketches, not a complete tested program):

```python
# Vector panels: harmonize first; share explicit class boundaries.
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, len(frames), figsize=(12, 5), layout="constrained")
# frames contains comparable GeoDataFrames in one verified target CRS.
# breaks is a single documented set of boundaries computed for all panels.
for ax, gdf, title in zip(axes, frames, titles):
    gdf.plot(column="rate", ax=ax, scheme="UserDefined",
             classification_kwds={"bins": breaks[1:]},
             cmap="YlOrRd", legend=False,
             missing_kwds={"color": "#d9d9d9", "label": "No data"})
    ax.set_title(title)
    ax.set_axis_off()
```

GeoPandas/mapclassify API details, `bins` conventions, and how to construct one shared legend can vary by version and classifier. Inspect the installed docs and actual class assignments; a class-boundary list passed as an option is not proof the panels truly share those classes. If the continuous measure is appropriate, explicitly share normalization and create one matching colorbar. For raster panels, a common Matplotlib `Normalize(vmin=..., vmax=...)` and identical colormap is a direct pattern:

```python
from matplotlib.colors import Normalize
norm = Normalize(vmin=shared_min, vmax=shared_max)
image = ax.imshow(array, cmap="viridis", norm=norm, extent=extent)
# Create a shared colorbar from a representative image after plotting panels.
```

For diverging maps, use a normalization centered at the meaningful midpoint (for example, a suitable `TwoSlopeNorm` where supported) and label the midpoint. For continuous raster/vector maps, ensure a single shared legend/colorbar truthfully represents all panels. Inconsistent cmap, norm, units, or nodata styling defeats shared scaling.

Transform vectors only after confirming source CRS; record target CRS. For raster reproject/warp, preserve and check transform, dimensions, nodata and resampling method. Avoid untracked in-place data mutation; save inputs/outputs and parameters or a concise processing log. Set random seeds for stochastic sampling/classification where relevant.

### Geographic falsification of apparent change

Inspect at least one unit with revised boundaries, a missing measurement in one period, a small denominator and a prominent visual change when available. Check whether the mapped shift survives a justified common geographic support and consistent measurement definition; if it arises from reporting changes, an unsupported interpolation, or a varying denominator, label that explanation. A shared palette and identical axis limits do not validate a temporal or cross-place scientific comparison.

## Verification: data, map, and exported artifact

A script that runs is not a validation. Use checks at three levels:

1. **Data assertions:** unique and expected join keys; row counts and unmatched IDs; units and time windows; valid geometries; CRS present and expected; bounds in plausible ranges; values finite/plausible; null/nodata counts; denominators positive where required; derived values reconcile to source numerator/denominator; comparable raster grids and valid-cell coverage. Investigate anomalies rather than silently dropping them.
2. **Encoding assertions:** assert every panel uses the same relevant CRS, extent/axis limits, colormap, normalization or class breaks; verify same known input values map to same color/bin. Print/share the class boundaries and count observations per class, including under/over-range and missing values. Confirm one legend describes the actual colors and units. For a difference map, test that identical inputs produce zero, sign conventions are correct, and percent-change behavior at zero is handled.
3. **Visual/export QA:** save using the requested format, DPI, dimensions and fonts; reopen or render the actual PNG/PDF and inspect at final intended size. Check map alignment, panel order, clipping, legibility, labels, legend placement, color contrast, missing-data key, scale bar/north arrow only where appropriate, and whether important geography is obscured. Check metadata and file exists/nonempty. When visual appearance matters, inspect the rendered pixels, not only code or notebook display. If final output is interactive, test its behavior in the target viewer too.

Expected outcome: the reader can identify the comparison, understand the value units and scale, distinguish missingness from values, and compare panels without being misled by inconsistent processing or encodings. State unresolved caveats (for example boundary changes, rate instability, or non-comparable resolution) alongside the delivered map.

## Common high-impact failures

- Independently classifying each time/region then comparing colors as if they meant the same value.
- Using counts where the question concerns rates, or selecting a denominator without subject-matter justification.
- Merging by row order or silently accepting unmatched geography IDs.
- Assigning a CRS label instead of reprojecting; plotting longitude/latitude as planar distances or areas.
- Comparing rasters with different grids, nodata masks, units, or resampling methods.
- Using different panel extents or silently cropping one panel; confusing the viewer with map-size differences.
- Showing missing/suppressed values as zero, or treating no-data polygons as low values.
- Reporting percent change with zero/near-zero baseline or hiding starting levels in a change-only map.
- Using an unsuitable palette or a legend that does not match plotted values/classes.
- Trusting a successful `savefig` or a plausible notebook preview without inspecting the final export.

## Evidence and limits

The core implementation guidance is based on official GeoPandas guidance for choropleth classification and CRS transformation, Matplotlib's shared-normalization example, CRAN's RColorBrewer palette semantics (general cartographic semantics, not a Python API reference), and the UK Office for National Statistics service-manual recommendations on rates and temporal change. These sources are linked in the package references. APIs evolve: verify installed package versions and rendered results. This build has no independent user evaluation or executable correctness tests; the text is reusable guidance, not proof a future map is valid.

## Decision rules and supporting evidence

### shared-comparison-encoding

When: When two or more panels compare the same quantitative variable with the same units and the reader is expected to compare magnitudes directly.

Action: Use one shared normalization or explicitly shared class-break list and one matching legend; derive limits/breaks from pooled comparable observations or a justified fixed reference range. For raster panels, pass a shared Matplotlib Normalize and cmap to all imshow calls. For GeoPandas choropleths, use identical user-defined breaks rather than independently classifying each panel.

Limits: Only use shared scaling when values represent the same construct, units, and meaningful support. Shared scales can compress within-panel variation when distributions differ. For incomparable variables, use clearly separated legends or a carefully defined dimensionless measure. Explicitly handle out-of-range and missing values.

Check: Test that a known numeric value maps to the same color/bin in each panel and that legend limits/classes match. Check pooled min/max and missing/out-of-range counts; inspect all panels at intended display size.

Sources: [Multiple images with one colorbar](https://matplotlib.org/3.9.2/gallery/images_contours_and_fields/multi_image.html), [Choropleth maps — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/choropleth.html)

### projection-is-not-relabeling

When: When combining map sources whose CRS differ, or selecting a map projection for a regional/global comparison.

Action: Confirm source CRS metadata first. Transform coordinates with GeoDataFrame.to_crs(target_crs) for common display CRS; choose projection appropriate to area, shape, distance, or other property being compared. Set extents consistently across panels when directly comparing aligned geography.

Limits: Never call set_crs or overwrite CRS to make layers appear aligned unless you are correcting a verified missing/incorrect CRS label; set_crs assigns CRS metadata and does not reproject coordinates. A shared CRS cannot eliminate projection distortion; very large or cross-dateline geometries may need special handling.

Check: Inspect CRS objects and source metadata; check transformed extents/known control coordinates and overlay boundaries for expected alignment. Verify the projection property is suitable to the comparison and panels share extent/axis limits where intended.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### choose-comparable-measure

When: When thematic polygons have different population/area sizes, or when datasets cover different periods, definitions, units, boundaries, or resolution.

Action: Define the real geographic difference being investigated and whether the observation populations, boundary vintages, underlying processes and data-collection footprints are comparable. Before styling, document the measure, unit, time and geographic support in each source; harmonize definitions and boundary/measurement support or disclose incompatibility. For choropleths of comparable geographic units, map a meaningful rate/percentage or density rather than raw totals when the intended comparison is relative intensity; choose the denominator that matches the phenomenon. For temporal comparison consider mapped difference or rate-of-change when that directly answers the question, retaining source values for context.

Limits: Do not automatically divide by population or area: denominator must be substantively meaningful and may require age-standardization, exposure, or another domain-specific denominator. Rates based on small denominators are unstable; preserve counts/context and communicate uncertainty where material. Difference/rate calculations require consistent units, time intervals, boundary support, and zero/negative handling.

Check: Reconcile derived values to source numerator/denominator; check units, denominators, missingness, zero denominators, boundary coverage, and paired observation counts. Confirm that the transformed measure answers the comparison question and label it accurately.

Sources: [Other charts and maps: Choropleth maps – Data visualisation – Service manual – Office for National Statistics](https://service-manual.ons.gov.uk/data-visualisation/chart-types/choropleth-maps), [Other charts and maps: Choropleth maps – Data visualisation – Service manual – Office for National Statistics](https://service-manual.ons.gov.uk/data-visualisation/chart-types/choropleth-maps)

### choose-map-form-for-question

When: At the start, identify whether the user wants levels by place/time, direct change, relative ranking, overlap, or spatial pattern; for two or more snapshots, choose between matched panels and a derived change map.

Action: Use aligned small multiples for levels when readers need each period's geographic pattern and context; use a difference or percent/rate-of-change map when change itself is the principal question and inputs are comparable; use overlay only when overlap/intersection is the target and visual occlusion can be managed. For comparison panels, keep geography, panel order, extent and visual grammar consistent; show missing/not-applicable separately from zero.

Limits: A single difference surface hides absolute starting/ending levels and may amplify noise; percentages are undefined with zero baseline and unstable near zero. Matched panels require identical encoding to support direct comparison. A conventional choropleth implies value across polygon areas; use points, dasymetric methods, or another design if within-unit location is the question.

Check: State the comparison question in one sentence and verify the selected design answers it without requiring readers to mentally subtract unlike scales. Check panels' order and geographic alignment, inspect overlap/occlusion and explicitly distinguish zero, missing, and not applicable.

Sources: [Other charts and maps: Choropleth maps – Data visualisation – Service manual – Office for National Statistics](https://service-manual.ons.gov.uk/data-visualisation/chart-types/choropleth-maps)

### verify-before-delivery

When: Before returning a comparative map or final data product, after plotting and exporting each map artifact.

Action: Check joins and derived measures; programmatically compare CRS, bounds, axis limits, normalization/class breaks, units and missing-value counts across panels. Export to requested format and inspect the actual rendered artifact at intended size for clipping, alignment, legibility, legend correctness, contrast, and omissions. Preserve assumptions and processing parameters.

Limits: Passing assertions or writing a file does not establish scientific validity or clear communication. Automated checks cannot judge whether the design answers the audience's question; pair them with data review and visual inspection. Verify current APIs and renderer behavior.

Check: Run data-level assertions for join counts, bounds, CRS, missingness, and shared scale; render/reopen the exported image or PDF, inspect at final size, and confirm the legend accurately encodes plotted values.

Sources: [Choropleth maps — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/choropleth.html)

### palette-matches-data-type

When: When choosing a palette for ordered numeric values, signed differences, or unordered categories.

Action: Choose sequential lightness progression for low-to-high ordered values, a diverging palette with a meaningful critical midpoint for signed deviations, and distinct qualitative hues for unordered categories. Preserve intuitive direction and provide adequate contrast; differentiate missing data rather than encoding it as a data value.

Limits: Palette families are not a substitute for checking accessibility, number of classes, print/display medium, or category count. Diverging scale needs a meaningful midpoint; qualitative palette does not encode magnitude. Confirm choice in context and use a separate value legend.

Check: Inspect ramp order and legend against data semantics; test grayscale and color-vision accessibility where relevant; verify categories remain distinguishable and missing-data symbol is not confused with any class.

Sources: [RColorBrewer/man/ColorBrewer.Rd at master · cran/RColorBrewer](https://github.com/cran/RColorBrewer/blob/master/man/ColorBrewer.Rd), [RColorBrewer/man/ColorBrewer.Rd at master · cran/RColorBrewer](https://github.com/cran/RColorBrewer/blob/master/man/ColorBrewer.Rd)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual skill: no executable checks for the current package, and no independently supplied validation suite was available (the configured-suite check request reported none).
- Illustrative GeoPandas plotting pattern was smoke-tested with GeoPandas 1.2.0 and Matplotlib's Agg renderer on simple point data; this checks basic API execution/rendering only, not GIS correctness, full legend design, cross-version compatibility, or cartographic quality.
- No independent expert review or unseen-task evaluation establishes semantic accuracy or superiority to a baseline agent.
- Projection selection, denominators, uncertainty treatment, classification, and visual design remain task/data/audience dependent; cited sources provide guidance but do not validate future datasets.
