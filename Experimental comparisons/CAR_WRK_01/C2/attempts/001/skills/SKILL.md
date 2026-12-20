# Python GIS Agent: Coordinated Thematic Mapping

## Purpose
Create a set of maps designed to be read together—small multiples, time series, scenario comparisons, map series, or coordinated layers—so that visual differences reflect the data/task rather than accidental changes in extent, projection, classification, symbolization, or layout. Coordinate only what should be comparable: a uniform visual template does not require a shared numeric scale when the variables have different units or meanings.

## Geographic comparison determines the map series

**Coordinating maps is a geographic comparison problem before it is a shared-legend or subplot problem.** Define what differs among places or times and which differences can legitimately be compared before drawing identical panels.

1. **Specify the phenomenon and estimand:** Are panels comparing the same population's rate over time, service opportunity under scenarios, total burden, or distinct variables? Shared colors cannot make unlike quantities comparable.
2. **Establish spatial and temporal equivalence:** Check boundary vintages, extent, source coverage, population/denominator, observation periods, and collection methods. Decide whether a documented crosswalk, stable common geography, or explicit non-comparability is scientifically defensible.
3. **Choose visualization to support the inference:** Shared breaks and colors are necessary when the same color means the same value across panels. Distinct units require separate labeled scales; per-panel ranks cannot support claims that absolute levels have changed.
4. **Diagnose apparent change geographically:** Emerging clusters may reflect real processes, boundary revisions, denominator changes, new sensors, missing areas, geocoding, or classification. Test alternative explanations against raw observations before reporting a pattern.
5. **Interpret uncertainty and spatial support:** A polygon's value is an aggregate, not an individual condition; preserve source sampling limits and spatial heterogeneity.

**Decision record:** geographic phenomenon and support; population, period and measurement comparability; classification and shared-scale rationale; possible collection/scale artifacts; and the defensible comparison claim.

## Core concepts and choices
- **Small multiples/map series:** repeated map panels with a stable frame, geography, layout, and encoding. Useful for comparing places, periods, scenarios, or variables.
- **Common scale vs. panel-specific scale:** Use one shared continuous normalization or common class breaks when the audience must compare absolute values between panels. Use separate clearly labeled scales when quantities have different units or incomparable meanings. Panel-specific normalization can reveal within-panel spatial pattern but hides between-panel magnitude differences; say so explicitly.
- **Classification:** continuous mapping uses a numeric normalization; classified mapping groups values into bins. For a comparison series, calculate breaks once from the pooled/appropriate reference data or set policy thresholds, then reuse exactly. Independently applying quantiles or natural breaks per panel makes colors mean different values. Per-panel classification can be justified for within-map rank/pattern comparison, but must be labeled and should not be read as absolute comparison.
- **Color semantics:** sequential ramp for ordered low-to-high quantities; diverging ramp centered on a meaningful reference (zero, target, or baseline) for signed deviations; qualitative palette for nominal classes. Use perceptually distinguishable, color-vision-conscious palettes and adequate contrast. A midpoint must be encoded at the midpoint of the normalization, not merely look visually central.
- **Geographic coordination:** common CRS/projection, geographic coverage, extent, aspect, boundary geometry, and scale where possible. Avoid comparing differently cropped panels unless the framing difference is deliberate and disclosed.
- **Normalization is not classification:** Matplotlib `Normalize` maps a continuous range; `BoundaryNorm` maps values to discrete classes. Both require explicit consistency across panels for like-for-like comparison.

## Workflow
1. **Define the geographic comparison before the layout.** Establish what places, populations, phenomena and periods each panel represents; check compatible units, denominators, collection methods, geography vintage and spatial support. Decide whether absolute level, rank, change, category or spatial pattern is scientifically comparable; use shared scales only when equal colors should represent equal values.
2. **Validate inputs and geography.** Check geometry validity/empties, CRS, keys, duplicate records, missing/zero distinction, value type, units, denominators, and study-area coverage. For rates, verify numerator/denominator and consider instability in small populations. Join attributes to geometry with explicit key checks; report unmatched records and duplicated keys.
3. **Harmonize panel data.** Align spatial units and time/scenario definitions. If boundaries change, document crosswalk/areal interpolation or restrict to stable geographies; do not silently compare mismatched polygons. Compute pooled range/breaks after deciding the comparison population and treatment of missing/outliers. Keep an untouched source and reproducible transformations.
4. **Design encodings.** Select map type and palette based on measurement scale and task. Pick common normalization/breaks for comparable panels. For change maps, state baseline and change metric; center diverging colors on zero (or the meaningful threshold) and use symmetric limits if positive/negative magnitudes should be visually balanced. Do not clip outliers silently; if clipping is needed, show saturation/limits and document it.
5. **Build a reusable panel function.** Pass axes, data column, shared normalization or shared bins, palette, titles, and missing-data style explicitly. Use GeoPandas with Matplotlib for static maps; use Cartopy where explicit projection control, graticules, or map surrounds are needed. Keep boundaries, line weights, fonts, and panel order consistent. A single shared legend/colorbar is appropriate only if encodings truly match; otherwise use individual legends, clearly labeled with units.
6. **Compose for reading.** Use consistent panel sizing/order, concise titles (variable, year/scenario, units), one clear headline/subtitle explaining comparison and source, and appropriately placed legend(s), scale bar/north arrow only when useful. Remove redundant axes clutter but preserve geographic context. Ensure the legend does not obscure map content. Render at target output size and inspect visually.
7. **Export and document.** Save with deliberate DPI/vector format, tight but not clipped layout, readable labels, and reproducible metadata (source, date, CRS/projection, units, classification method/breaks, missing/outlier treatment, and software versions as appropriate).

## Python implementation patterns
Use one shared `Normalize` object for continuous comparable data; use one `BoundaryNorm` for discrete shared breaks. For diverging data, use `TwoSlopeNorm(vcenter=0, vmin=..., vmax=...)` or explicit symmetric limits when justified. Create one `ScalarMappable` for a shared colorbar. Example:

```python
import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np

# frames: GeoDataFrames, same geometries/CRS; each has value_col
vals = np.concatenate([g[value_col].to_numpy(float) for g in frames])
finite = vals[np.isfinite(vals)]
norm = mpl.colors.Normalize(vmin=finite.min(), vmax=finite.max())
cmap = "viridis"  # sequential: suitable for ordered nonnegative values

fig, axes = plt.subplots(1, len(frames), figsize=(4 * len(frames), 4))
for ax, gdf, title in zip(np.atleast_1d(axes), frames, titles):
    gdf.plot(column=value_col, ax=ax, cmap=cmap, norm=norm,
             edgecolor="white", linewidth=0.15,
             missing_kwds={"color": "#d9d9d9", "label": "No data"})
    ax.set_title(title)
    ax.set_axis_off()
sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
fig.colorbar(sm, ax=np.atleast_1d(axes).tolist(), label="Value (units)")
fig.tight_layout()
```

For common bins, calculate/store boundaries once, then pass the same `BoundaryNorm(boundaries, cmap.N)` to each panel and construct labeled ticks from those boundaries. For direct categorical values, use a fixed category-to-color dictionary and the same category order across maps; distinguish absent category from missing observation. GeoPandas `scheme=` classifiers are convenient for a single map, but do not independently call a classifier panel-by-panel when the goal is direct comparison. For common classified panels, calculate common breaks explicitly (or use a classifier once over the chosen pooled/reference values), inspect the break values, and reuse them.

Practical Python stack: `geopandas`, `pandas`, `numpy`, `matplotlib`; `mapclassify` for classification; `pyproj`/GeoPandas CRS tools for projection; `contextily` only when a suitable basemap is needed; `cartopy` for advanced projection-aware composition. Check the installed library versions and signatures before relying on a parameter from a newer release.

## Assumptions and method selection
- Choropleth shading assumes the mapped variable is meaningfully associated with enumeration areas. Map normalized rates/ratios rather than raw totals when the analytical question concerns prevalence/intensity; use proportional symbols/dot density for totals where appropriate. Rates from small denominators may require uncertainty/stabilization rather than direct ranking.
- A shared scale is meaningful only for compatible units, definitions, spatial supports, and time references. Different variables should not share a colorbar merely for visual convenience.
- Fixed boundaries and spatial support are prerequisites for clean temporal/place comparison; if not met, disclose harmonization limitations.
- Equal-area projections are often useful when area comparisons or area-based statistics matter. Choose a projection appropriate to location/extent and purpose; avoid measuring distances/areas in geographic degrees.
- Quantiles preserve counts per class but class values differ by dataset; equal intervals have intuitive numeric meaning but may yield uneven populations; natural breaks emphasize clusters in a particular distribution and are not inherently comparable across datasets. Choose based on the task, not habit.
- Small multiples usually outperform a single overloaded map when comparison is between a few variables/periods; use bivariate or multivariate encoding only when simultaneous joint interpretation is necessary and a suitable legend can remain legible.

## Common errors and remedies
- **Colors not comparable:** panel-wise auto ranges or per-panel classification. Fix shared norm/breaks or label clearly that each panel is independently scaled.
- **Misleading shared legend:** variables have different units, different transformations, or different reference distributions. Provide separate labeled legends or standardize values with an explicit, defensible interpretation.
- **Wrong data join:** IDs have different types, leading zeros were dropped, duplicate keys multiply rows, or unmatched units disappear. Normalize key representation carefully and assert row counts, uniqueness, and unmatched counts.
- **No-data looks like zero:** explicitly style and label missing/suppressed/out-of-area values; never coerce NaN to zero just to color every polygon.
- **Rates hide denominator problems:** compute denominator and coverage diagnostics; consider masking small samples or showing uncertainty.
- **Projection/extent drift:** confirm a common CRS and set shared extent/aspect; inspect coastline/boundary alignment and avoid treating degrees as planar distances.
- **Outliers flatten the ramp:** inspect distributions and quantiles; use a justified transformation, robust bounds, or explicit clipping/saturation marks—not a hidden panel-specific stretch.
- **Visual overload:** boundaries too heavy, too many classes, too-small labels, large empty margins, inconsistent panel order, or legend obscures the map. Simplify and inspect at intended display/print size.
- **Classification edge cases:** duplicate break values, out-of-range values, all-NaN or constant data, and bins with no observations can break colorbar labeling or obscure meaning. Check unique values and per-bin counts; handle degenerate data explicitly.
- **Invalid geometry or CRS metadata:** validate geometry and CRS before overlay/reprojection; do not assign a CRS label as a substitute for transforming coordinates.

### Geographic interpretation gate

Inspect prominent increases, decreases, clusters and gaps against original measurements, populations, monitoring coverage and unit boundaries. Check discontinuities produced by changes in geography, unstable denominator units and missing observations, and compare fixed versus per-panel classification when this materially changes the conclusion. If geographic trends change after a defensible harmonization of support, disclose the sensitivity. Explain whether the map shows change in the phenomenon or change in how it was recorded or represented.

## Verification and expected outcomes
A successful result is a coherent, legible map series where the intended comparisons are effortless, legends communicate the value mapping faithfully, and every panel shares exactly the intended reference frame and encoding.

Run programmatic checks before delivery:
- Validate each panel has expected geography and no accidental row multiplication or loss; compare key sets and report missing/unmatched units.
- Assert CRS equivalence, valid/nonempty geometries, units, column numeric/categorical types, and nonzero/nonmissing counts.
- Assert every comparable panel uses the exact same normalization object/range or identical class boundaries, palette mapping, and category order. Verify the meaningful midpoint (e.g. zero) maps to the palette midpoint.
- Print and inspect min/max, quantiles, missing counts, out-of-range counts, and class counts for every panel; ensure class-break labels describe actual boundary semantics and units.
- Check that all expected categories/colors and missing-data symbols appear and that no category is silently omitted.
- Save the figure, then reopen/inspect the actual rendered output. Check text clipping, legend/ticks, panel ordering, boundary alignment, color contrast, and readability at final size. Programmatic checks cannot establish visual clarity; use a human visual review.
- If change maps communicate temporal change, verify the change formula and baseline independently, then test whether meaningful changes survive the selected classification; a shared scale alone does not guarantee change visibility.

## Evidence and references
- GeoPandas, “Mapping and plotting tools” and “Choropleth maps”: https://geopandas.org/en/stable/docs/user_guide/mapping.html and https://geopandas.org/en/stable/docs/user_guide/choropleth.html
- Matplotlib, “Colormap normalization”: https://matplotlib.org/stable/tutorials/colors/colormapnorms.html
- ColorBrewer, “Color scheme types”: https://colorbrewer2.org/learnmore/schemes_full.html
- Schiewe, J. (2024), “Task-Oriented and Change-Preserving Data Classification for Multi-Temporal Choropleth Maps,” https://doi.org/10.1007/s42489-024-00163-z. Supports making temporal change task explicit and checking that important value changes survive classification.
- Fan et al. (2023), “GeoLinter: A Linting Framework for Choropleth Maps,” https://doi.org/10.1109/TVCG.2023.3322372. Supports checking classification, symbology, projection, units/normalization, and treating automated linting as assistance rather than a substitute for deciding whether a choropleth suits the task.
- Pál & Veres (2026), “Communicating Geoscientific Information to Hikers: A Medium-Scale Geotourist Map Series in Hungary,” https://doi.org/10.1007/s12371-026-01394-4. Illustrates consistent series styling while allowing map-specific legends when content differs.
