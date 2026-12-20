# Python GIS for socioeconomic–land-cover associations

## Purpose and boundaries
Use this skill to plan, implement, interpret, and verify descriptive or inferential associations between area-level socioeconomic measures and land-cover composition or change. Typical inputs are polygon reporting units, classified raster or polygon land cover, socioeconomic tables, and possibly multiple dates. Adapt the workflow to the question and data; no universal geography, class legend, model, or significance cutoff is assumed.

Routine spatial association is not causal inference. Area-level results describe places, not necessarily residents or individual behavior (ecological fallacy). Causal claims require an identified causal question and a defensible design, temporal ordering, confounder strategy, and assumptions beyond overlays or ordinary regression. This skill does not replace remote-sensing accuracy assessment, jurisdiction-specific privacy rules, or specialized causal/spatial econometric review.

## Geographic social–environmental mechanism before correlation

**A socioeconomic attribute and a land-cover fraction may align in the same polygons while describing different processes, populations and scales.** Start from the real mechanism the question seeks: whether residents experience nearby vegetation, whether income covaries with developed land, whether zoning and urban growth relate to inequality, or whether land-cover change follows demographic change. Those hypotheses require different exposure locations, source dates and spatial supports.

Define whether land cover is observed vegetation, canopy over inhabited blocks, impervious surface, land use or a categorical map; these cannot be interchanged because a raster has matching classes. A tract's tree-cover percentage includes parks, undeveloped land and uninhabited areas, which may not represent residents' experience or access. Socioeconomic variables often have survey uncertainty, denominator differences, population selection and boundary vintage. Avoid treating a percentage as a directly observed individual attribute or silently reconciling censuses with imagery from a different decade.

Choose areal summaries only where the polygon meaning fits the mechanism. If residential exposure matters, assess land cover around inhabited homes or credible population distribution rather than relying only on total administrative area. If the question concerns regional development, physically meaningful land-cover conversion across comparable products may matter more than individual access. Check ecological inference, spatial dependence and the compositional constraint that all cover proportions sum to one; a negative association may be mathematically induced by class shares rather than a distinct geographical relationship.

**Decision contract:** hypothesized social–environmental relation, socioeconomic population/support and uncertainty, land-cover ontology and dates, valid geographic aggregation or exposure model, confounders/MAUP, selected statistic, evidence limits and alternative geographic explanations.

## Start with the question and the support
Before coding, write down:
- The unit of analysis and target population/area; what a row in the eventual analysis means.
- The outcome, exposure, time window, and estimand: e.g., association of tract-level poverty rate with percent tree cover, or change in land-cover share versus change in a socioeconomic rate.
- Whether the goal is description, prediction, adjusted association, or causal effect. Do not let an available method redefine the question.
- Why the reporting geography is suitable. Census tracts, municipalities, grids, and watersheds represent different processes and are not interchangeable.

Areal aggregation creates the modifiable areal unit problem (MAUP): estimates can change with scale and zone boundaries. Choose the smallest meaningful and defensible support available, not whichever support produces the strongest result. Where feasible, compare a small number of substantively plausible scales or zonations and describe instability.

## Prepare and align the inputs
1. **Audit provenance and measurement.** Record source, version, date/reference period, CRS, geography vintage, identifier, units, denominators, suppression/missingness, and land-cover legend/class crosswalk. A land-cover map's nominal date, classification accuracy, minimum mapping unit, and class definitions matter. Do not equate a class label across products without checking its definition.
2. **Check time compatibility.** Socioeconomic census periods and land-cover acquisition dates may differ; disclose the gap. For change analyses, use compatible legends and comparable spatial support. A transition table or class-by-class change matrix is preferable to treating mismatched class codes as equivalent. Distinguish real change from classification/product changes.
3. **Check geometry/CRS.** Confirm CRS is defined and correctly assigned. `set_crs` labels known coordinates; `to_crs` transforms them. Reproject vector layers to the same suitable CRS before geometric operations; use a locally appropriate projected/equal-area CRS for areas and distances rather than measuring degrees. Validate geometries, empty/null shapes, duplicates, overlaps, boundary slivers, and coverage. Keep source copies unchanged.
4. **Inspect socioeconomic measures.** Keep counts, rates, percentages, medians, and indices distinct. A rate needs its denominator; a count may reflect population/area size. Do not average rates without denominator weights when the intended combined rate is a population-weighted rate. Review suppressed, zero, and missing values separately.

If boundaries differ, prefer source data already tabulated on a shared target geography when available. Otherwise, transfer values only with an explicit model. Areal weighting allocates in proportion to overlap area and assumes uniform within-source-zone distribution; that can be poor for population counts. Population-weighted or dasymetric interpolation can improve allocation only when ancillary data represent the attribute distribution. Counts, rates, and averages do not share one universally correct transfer rule. Label transferred estimates and compare totals/uncertainty where possible.

## Summarize land cover to analysis units
Choose the method according to data type and intended measure:

- **Categorical raster:** compute valid-pixel counts or class area for each reporting polygon, then divide by an explicitly chosen denominator (valid mapped area, land area, or total polygon area). State which. Preserve NoData separately from class code 0 and from a true zero. Raster boundary inclusion matters: pixel-center/default inclusion and `all_touched=True` can yield different edge totals. Test the default and an alternative when small polygons, narrow features, or coarse pixels make edge effects consequential. If pixel area varies materially across the study area, use an equal-area grid or pixel-area weighting rather than raw pixel counts.
- **Exclusive vector land-cover polygons:** intersect reporting units and cover polygons in an appropriate projected/equal-area CRS, calculate intersection area, and summarize by unit and class. This estimates area shares only if classes are mutually exclusive and coverage is understood. Resolve overlaps, gaps, slivers and water/non-land categories deliberately; do not silently force shares to sum to one.
- **Spatial joins:** use for genuinely one-to-one spatial assignment or point-in-polygon relationships. Boundary predicates can assign points differently; polygon-to-polygon joins can create multiple rows. A join does not apportion area. For multiple overlaps or proportions, use intersection/overlay and aggregate intentionally.

Example sketch for exclusive vector cover polygons (not a universal helper):
```python
units_p = units.to_crs(equal_area_crs)
cover_p = cover.to_crs(equal_area_crs)
pieces = geopandas.overlay(
    units_p[["unit_id", "geometry"]],
    cover_p[["class", "geometry"]],
    how="intersection",
)
pieces["area"] = pieces.geometry.area
by_class = pieces.groupby(["unit_id", "class"])["area"].sum().unstack(fill_value=0)
shares = by_class.div(by_class.sum(axis=1), axis=0)
```
This denominator is mapped intersected area, not automatically total land or total unit area. Compare intersection totals to target-unit area and inspect missing coverage before interpreting shares. Check that shares sum to one only where the data are intended to partition the chosen denominator.

For raster workflows, align polygon CRS to raster CRS before masking; verify raster transform, resolution, extent, categorical band, scale, and nodata metadata. `rasterio.mask` behavior depends on `all_touched`, `crop`, and nodata settings; its documented fallback nodata value can be 0 when the source does not define nodata, which is unsafe if zero is a valid class. Prefer masked arrays or an explicit, validated nodata policy. Handle polygons outside the raster extent as uncovered, not as zero land cover.

## Choose methods that match the variables and question
Start with data summaries and visualizations, then select an analysis:

- **Descriptive association:** plot paired values; report sample size, missingness, effect size and uncertainty where warranted. Pearson correlation describes linear association and is sensitive to outliers; Spearman/Kendall can suit monotonic ordinal/rank relationships but are not a cure for confounding or spatial dependence. A nonlinear pattern may need a curve/smoother or stratified summary rather than one correlation coefficient.
- **Adjusted association:** choose a response model from the outcome's meaning and support. Continuous outcomes may use linear models if residual/functional assumptions are plausible; counts may need Poisson or negative-binomial models and a defensible exposure offset; binary outcomes need an appropriate binomial model; bounded proportions may use fractional response or beta-type models when assumptions and boundary values permit. These are options, not defaults. Check zeros/ones, overdispersion, denominator variability and small-sample behavior. Do not fit many predictors to a small number of areas.
- **Land-cover compositions:** cover fractions are constrained and sum to a total, so separate unconstrained regressions for every class can create collinearity and misleading coefficient interpretations. If the question concerns relative composition, consider compositional methods (e.g., log-ratio coordinates) after addressing zeros and choosing a meaningful reference/contrast. If a single class share is the outcome, state that increasing one class necessarily displaces other cover and interpret accordingly. Alternatives include a pre-specified ecological grouping or a class-specific area outcome; justify it substantively.
- **Spatial structure:** nearby units often resemble each other. Inspect maps and test global spatial autocorrelation (e.g., Moran's I) for variables and, especially, fitted-model residuals using a justified spatial weights matrix. Queen contiguity counts a shared vertex; Rook requires a shared edge; distance/K-nearest weights answer different neighborhood questions. Document the choice, standardization and treatment of islands/disconnected units. Moran's I is a diagnostic/test, not a correction, covariate, causal method, or automatic license to choose a spatial lag/error model. If residual dependence remains, decide whether a spatial model, cluster/spatially robust uncertainty, respecification, or explicitly descriptive inference fits the estimand; get specialist review for consequential claims.

Covariates should be chosen from the substantive question and a causal/measurement rationale, not selected solely by p-value. Consider urbanicity, region, population density, topography, and policy context only when relevant and measured appropriately. Examine nonlinearities, leverage, residual heteroskedasticity, collinearity, influential areas, and spatial residual pattern. Do not interpret a coefficient as the effect of changing land cover unless the design supports that claim.

## Python implementation patterns
Common ecosystem: `geopandas`/Shapely for vectors, `pyproj` for CRS, `rasterio` (and optionally a zonal-statistics package) for rasters, `pandas`/`numpy` for tables, `statsmodels` or SciPy for conventional analysis, and `libpysal`/`esda` for spatial weights and diagnostics. Check installed versions and current API signatures; documentation examples may target different versions.

A robust workflow should:
- Use stable IDs for joins; assert uniqueness before/after each join. Avoid relying on row order or index coincidence.
- Make CRS transformations explicit and verify bounds/overlays visually or with known control features. Never change CRS metadata just to silence a mismatch.
- Keep raw class codes and source fields; create documented crosswalks rather than overwriting them.
- Preserve nodata/missingness through summaries. Record denominators and units in column names or metadata.
- Use fixed seeds for permutation-based diagnostics, retain model formula, spatial weights specification, versions and parameters, and save a compact analysis table before modeling.
- Make intermediate checks inexpensive and repeatable. Warn or fail on unexpected cardinality, invalid geometry, absent classes, all-nodata zones, empty overlaps, non-finite values, or unexpected missingness.

## Common failure modes and repairs
- **CRS mismatch or wrong units:** overlays look empty/shifted or areas are implausible. Verify CRS metadata, transform correctly, inspect bounds and a known location.
- **One-to-many join mistaken for one-to-one:** row count inflates and socioeconomic values are duplicated. Check key uniqueness and match multiplicity; use intersection weights or aggregate only when conceptually justified.
- **NoData treated as class 0 / all-zero coverage:** false land-cover shares. Inspect raster metadata and valid-cell counts; distinguish absent data from true category zeros.
- **Area treated as population:** large parks, water, industrial areas and uninhabited space make area-weighted population transfer implausible. Use appropriate ancillary population information or state the limitation.
- **Wrong denominator:** percentages of total polygon area differ from percentages of mapped land or valid cells. Name and report denominator and coverage.
- **Percentages used independently:** compositional closure produces unstable, counterintuitive coefficients. Reframe the contrast or use composition-aware methods.
- **Spatial autocorrelation ignored or over-corrected:** naive standard errors may be too optimistic, but using a spatial lag/error model without a question and diagnostics is also wrong. Inspect residuals, weights and intended estimand; compare defensible alternatives.
- **Scale fishing / causal language:** the most significant boundary or model is selected and reported as causal. Pre-specify primary choices where feasible, show sensitivity, and use bounded association language.
- **Raster dates/classification differences called change:** harmonize class definitions and evaluate classification uncertainty before estimating transitions.

### Geographic counterexamples and model limits

Inspect a census polygon containing a large uninhabited park, an area with strong land-cover change between statistical vintages, a dense neighborhood with low residential greenery but high overall tract vegetation, and a region with large demographic estimate uncertainty when present. Compare reasonable residential-weighted or alternative support measures to unweighted areal fractions where data allow. Determine whether the association can be explained by ecological aggregation, confounders, source dates or composition of class shares. A statistically significant cross-polygon association does not establish that individuals experience the mapped environmental condition.

## Verification and expected deliverables
Expected results should be a documented analysis table with one observation per intended unit (unless a repeated-measures design says otherwise), transparent land-cover measures and denominators, reproducible summaries, method-appropriate estimates, and conclusions limited to the measured data. Exact values cannot be predicted without inputs.

Before accepting a result, check:
1. **Input audit:** IDs, dates, CRS, boundaries, definitions, data ranges and missingness make sense; map extents overlap as expected.
2. **Geospatial accounting:** inspect valid raster coverage, cell/class counts and edge behavior; compare area intersections to polygon areas; verify target shares sum to the expected amount over the stated denominator; investigate uncovered, overlapping and duplicated assignments.
3. **Join accounting:** row counts and unique IDs are as expected; unmatched units are enumerated and explained, not silently dropped.
4. **Statistical checks:** paired sample is clear; estimates have plausible units and direction; model diagnostics, uncertainty, residual spatial structure and multiple-testing considerations are addressed as relevant.
5. **Independent spot checks:** hand-calculate a few units from source pixels or overlay fragments; compare a table to a diagnostic map; rerun after a small perturbation of boundary rule/class grouping/weights to reveal fragile results.
6. **Interpretation:** report scale, dates, class definitions, denominator, association type, uncertainty and sensitivity; distinguish observed values from interpolated estimates; avoid individual-level or causal inference unsupported by design.

## Evidence basis and limitations
The accompanying recorded rules link key decisions to inspected GeoPandas, Rasterio, and PySAL documentation and peer-reviewed work on census areal interpolation and MAUP. Those sources support specific implementation semantics and cautions; they do not validate any future dataset, code, model, or substantive finding. No jurisdiction-specific disclosure policy is supplied. Verify installed software versions and local data metadata for each task.

## Decision rules and supporting evidence

### align-before-association

When: Before joining observations or interpreting socioeconomic–land-cover associations, especially when source dates or reporting boundaries differ.

Action: Define the target estimand and spatial support; inspect dates, boundary vintages, class legends, measurement units, denominators, and missingness. Prefer matching vintages and a stable target geography. If transfer is necessary, choose an attribute-appropriate interpolation model and label estimates as modeled rather than observed.

Limits: A harmonized overlay does not make distinct dates or taxonomies equivalent. Area weighting assumes within-source-zone uniform density; population-weighted or dasymetric methods require valid ancillary data. Rates, counts, and averages need different transfer logic; do not treat a transfer as exact.

Check: Keep a data-alignment table with dates, CRS, geography vintage, variable definitions, denominators and class crosswalks; record transfer method and assumptions; compare totals and summarize unresolved mismatch before modeling.

Sources: [Interpolating U.S. Decennial Census Tract Data from as Early as 1970 to 2010: A Longtitudinal Tract Database](https://pmc.ncbi.nlm.nih.gov/articles/PMC4134912), [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### aggregate-by-measurement

When: When converting classified land-cover raster or polygons to socioeconomic reporting units, or transferring socioeconomic measures between different polygon systems.

Action: For raster classes, compute valid-cell class counts or area proportions by reporting polygon using a stated pixel inclusion rule and preserve NoData separately. For vector covers, calculate projected-area intersections and aggregate by target unit. Use direct spatial joins only when the relationship is truly one-to-one; use overlay/area weighting when shares or intersections matter. Transfer socioeconomic values only with an explicit variable-specific weighting model.

Limits: Raster edge inclusion and nodata defaults can alter totals; do not assume class code zero means missing. Area-weighting demographic counts can misallocate people. Overlapping cover classes, incomplete raster coverage, slivers, and polygon overlaps require explicit policies.

Check: Check CRS equality before geometry operations and use an appropriate projected/equal-area CRS for area; verify each target unit has expected valid-data coverage, class shares sum to approximately one over valid cells, allocated totals reconcile to source totals where conservation is intended, and no unintended duplicate rows or overlapping assignments remain.

Sources: [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html), [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html), [Interpolating U.S. Decennial Census Tract Data from as Early as 1970 to 2010: A Longtitudinal Tract Database](https://pmc.ncbi.nlm.nih.gov/articles/PMC4134912)

### select-method-to-question

When: When deciding whether to report correlation, regression, compositional analysis, or spatial diagnostics for area-level socioeconomic and land-cover variables.

Action: First establish which geographic social/environmental mechanism is being tested and whether polygon land-cover percentages correspond to the population's actual exposure or broader landscape context. Check socioeconomic population support, temporal direction, spatial sorting, cover composition and potential common causes. Start with a descriptive plot and effect size suited to variable types. Use Pearson only for approximately linear continuous relationships without influential anomalies; consider rank-based association for monotonic, skewed, or outlier-sensitive patterns. For covariate-adjusted questions, use a model matching the outcome (e.g., count, binary, continuous) and justify covariates; avoid treating every land-cover percentage as an independent unconstrained predictor because class shares are compositional. Inspect spatial autocorrelation in outcomes and model residuals using an explicitly justified weights matrix; consider spatially structured errors/models or spatially robust uncertainty only when diagnostics and inferential target warrant it.

Limits: Global Moran's I is a diagnostic/test for spatial pattern, not a correction for spatial dependence or a causal model. Weights choices affect results; islands, disconnected geometries, multiple testing, small samples, confounding, collinearity, and model misspecification need attention. Standard p-values from naive OLS may be unreliable under spatial dependence.

Check: State the estimand, response/predictor scales, weights definition and standardization; inspect scatterplots, nonlinearities, outliers, residual and spatial diagnostics, collinearity, and model assumptions; compare a small number of defensible alternatives and report changes in effect size and uncertainty.

Sources: [esda_morans_viz](http://pysal.org/notebooks/viz/splot/esda_morans_viz.html), [Spatial Weights - libpysal](https://pysal.org/libpysal/dev/user-guide/weights/weights.html), [Spatial Weights - libpysal](https://pysal.org/libpysal/dev/user-guide/weights/weights.html)

### interpret-aggregated-associations

When: When reporting area-level associations or comparing estimates across geographies, class definitions, time periods, or analytical specifications.

Action: Describe results as associations among area-level summaries, not individual behavior or causal effects. State the areal unit and temporal window, distinguish observed from interpolated quantities, provide uncertainty/effect sizes rather than p-values alone, and run sensitivity analyses over defensible scale/zoning, raster inclusion rule, class grouping, covariates, and weights where feasible.

Limits: Sensitivity analysis cannot identify the uniquely correct geography or remove ecological bias. Spatial units may encode policy and demographic mechanisms; do not select a scale solely because it maximizes significance. Suppress or aggregate outputs where confidentiality requirements apply.

Check: Compare signs, magnitudes, uncertainty intervals and sample coverage across a small set of substantively defensible specifications; map the data and residuals; explicitly identify conclusions that are stable versus scale- or specification-dependent.

Sources: [Incorporating geography into a new generalized theoretical and statistical framework addressing the modifiable areal unit problem](https://doi.org/10.1186/s12942-019-0170-3), [Incorporating geography into a new generalized theoretical and statistical framework addressing the modifiable areal unit problem](https://doi.org/10.1186/s12942-019-0170-3)

### verify-geospatial-pipeline

When: At each stage of a Python GIS workflow, especially before area calculation, raster masking, spatial joining, and model fitting.

Action: Use explicit CRS metadata; transform with to_crs rather than relabeling coordinates; choose a suitable projected or equal-area CRS for area; check spatial join cardinality/predicate, geometry validity, raster transform/CRS/resolution/nodata, and software versions. Add assertions for unique keys, expected row counts, coverage, shares, and reproducibility; retain code, input identifiers, parameters, and intermediate summaries.

Limits: A successful API call or plausible map is not proof of correct alignment. CRS assignment is not reprojection. Area projections distort differently across extents; raster boundary inclusion is an analytical choice. Verify current package versions and supported predicates rather than assuming API stability.

Check: Run a small hand-checkable fixture with known geometry and class counts; assert one row per target ID after aggregation, inspect invalid/missing geometries and unmatched features, independently reconcile sampled pixel/class sums and area totals, and render a diagnostic map or table to spot shifts, gaps, duplicate assignments, and NoData artifacts.

Sources: [https://geopandas.org/en/stable/docs/user_guide/projections.html](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Merging data — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/mergingdata.html), [rasterio 1.6.0.dev0 documentation](https://rasterio.readthedocs.io/en/latest/api/rasterio.mask.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance only: no executable helper or current run_checks suite was created.
- No independently supplied reference cases or external review were available; source acceptance and structural review do not establish semantic correctness or universal applicability.
- The skill cannot verify any future dataset, installed package version, raster/vector alignment, chosen statistical model, causal claim, or jurisdiction-specific privacy obligation; each must be checked for the actual task.
