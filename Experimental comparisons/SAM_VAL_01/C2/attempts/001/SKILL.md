# Python GIS Agent: Socioeconomic Spatial Association

## Mission and scope
Analyze how socioeconomic attributes are spatially patterned and whether values of one attribute are associated with neighboring values of another. Work primarily with areal data in GeoPandas/PySAL; adapt the workflow to points or grids only after defining a meaningful spatial interaction structure. Treat results as exploratory or model-based evidence at the analyzed geography—not as individual-level or causal conclusions by default.

## Geographic socioeconomic processes govern the association

**Spatial socioeconomic association is a question about real people, places and social processes—not an automatic application of Moran statistics to any two mapped columns.** Start with the substantive question: are nearby jurisdictions influenced by shared labor markets, commuting, residential segregation, access to services, environmental exposures or a diffusing regional process? Each implies different geographic units and neighbor relations.

Specify who each variable represents, how the numerator/denominator was measured, the observation period, survey/estimate uncertainty, and whether the attributes pertain to residents, workplaces or institutions. County and tract boundaries may be administrative reporting support rather than actual interaction boundaries. A bivariate Moran relationship between poverty in one area and education in adjacent areas is not the same as residents' individual correlation, and reversing variable order changes the geographic hypothesis.

Select the weights structure **from the posited geographic interaction**: shared borders may describe administrative contact, while travel or commuting markets may need network/flow links; a distance graph may bridge rivers or mountains that prohibit meaningful interaction. Inspect spatially uneven population support, islands and changed boundaries. Choose spatial scale and a small number of credible alternate supports before selecting an inferential test. A high-high pattern can result from broad spatial gradients, variable construction, small denominators or shared confounders as well as a meaningful neighbor relationship.

**Required decision record:** socioeconomic mechanism and direction, actual population and observation support, time and geography, weights and barriers, variable order and denominator, null model and multiplicity, uncertainty and limits on causal/individual interpretation.

## Core distinctions
- **Spatial autocorrelation (one variable):** whether similar/dissimilar values of a variable occur near one another. Global Moran’s I summarizes overall pattern; local Moran/LISA identifies local clusters and spatial outliers.
- **Cross-variable spatial association:** whether values of `x` at locations are related to values of `y` in neighboring locations. Bivariate Moran statistics commonly compare standardized `x_i` with the spatial lag of standardized `y`, `Σ_j w_ij z(y_j)`. This is directional: swapping x and y asks a different question. It is not the same as Pearson correlation, which compares co-located values and ignores the weights matrix.
- **Spatial regression:** estimates conditional relationships while representing spatial dependence in outcomes, errors, or neighboring covariates. It is distinct from descriptive Moran/LISA analysis and does not automatically establish causation.
- **Global versus local:** a global statistic can hide regional variation; local statistics can reveal it but entail many simultaneous tests. A significant local cluster is not, by itself, evidence of a mechanism.
- **Association versus hot spot:** Moran-type statistics measure similarity (high-high and low-low as well as outliers); Getis–Ord statistics target concentration of high/low values. Choose based on the question.

## Main methods and when to use them
1. **Geography-first maps, distributions, and scatterplots:** first verify that both variables represent compatible people, places and periods, and establish what geographic or social mechanism could link them. Map both variables, eligible denominators, uncertainty where available, missingness and geographic support; inspect skew/outliers, broad regional trends and a conventional x–y scatterplot. Use a bivariate map as descriptive context, not a significance test.
2. **Global Moran’s I:** test one variable for global spatial autocorrelation under a specified weights matrix. Positive values generally indicate similar neighboring values; negative values indicate dissimilar neighbors; the null expectation is usually near `-1/(n-1)` rather than exactly zero. The statistic and inference depend on weights, sample, and null/permutation scheme.
3. **Global bivariate Moran:** use only when the question concerns a substantively plausible relation between `x` in one location and `y` in its process-relevant neighboring locations. Specify which population, temporal direction and connection the weights represent; assess `x` and neighboring `y` (or vice versa), reporting variable order, standardization, weights and inferential method. Do not describe it as ordinary correlation or as proof that x causes y.
4. **Local Moran / LISA:** identify local high-high and low-low clusters, and high-low/low-high spatial outliers. Use local bivariate Moran for local cross-variable association. Report cluster quadrant conventions because PySAL and GeoDa codes can differ; label using signs/explicit documentation, not remembered numeric codes. Apply an explicit multiple-testing procedure (e.g., BH/FDR or a justified family-wise correction); unadjusted local p-values can create false discoveries.
5. **Geary’s C:** alternative global univariate statistic, relatively sensitive to local neighbor differences. Use as a complementary diagnostic, not a direct substitute for cross-variable association.
6. **Regression:** if the goal is conditional association, fit a substantively justified baseline OLS, inspect residual spatial autocorrelation and heteroskedasticity, then select a spatial specification. Spatial lag/SAR represents dependence through neighboring outcomes; spatial error/SEM represents spatially structured omitted error; SLX/SDM can represent neighboring covariates and/or outcomes. Use appropriate PySAL `spreg` diagnostics and compare theory, diagnostics, fit, and residuals. For lag/Durbin models report direct, indirect/spillover, and total impacts rather than reading coefficients as ordinary OLS marginal effects. GWR/MGWR may explore spatially varying relationships but requires bandwidth/scale selection, local collinearity checks, and validation; do not use it as a default fix for spatial autocorrelation.
7. **Rates and proportions:** never infer a stable spatial pattern from raw rates without checking denominators. For small or unequal populations, consider direct age standardization when appropriate and/or empirical-Bayes rate smoothing (e.g., PySAL `Moran_Rate`/`Moran_Local_Rate`). Preserve raw counts, denominators and smoothed values; explain the estimator and avoid smoothing away meaningful extremes.

## Data and assumptions checklist
- Define the unit of analysis, time period, population represented, outcome/exposure, and whether each field is a count, rate, share, index or estimate. Verify joins by stable IDs and check duplicates, unmatched records, missing values, zero/negative denominators and implausible ranges.
- Ensure one row per spatial unit and the feature order exactly matches the order used to build weights. Do not silently drop observations after weights are constructed. Handle missing values consistently before both weights and statistics.
- Validate geometries and CRS. Use a suitable projected CRS for planar distances/areas; do not interpret degrees as meters. For polygon contiguity, check multipart geometries, slivers, gaps, enclaves, islands and disconnected components. Queen means any shared boundary vertex; Rook requires a shared edge.
- Weights encode a substantive neighborhood/process assumption, not a neutral default. Choose contiguity for adjacent areal interaction; K-nearest neighbors for fixed neighbor counts (often useful with islands/irregular density); distance bands for a defensible interaction range; or network/flow weights when the process follows travel or commuting. Document the choice and test plausible alternatives. Check symmetry/directionality, islands, components, neighbor counts and weight transform. Row standardization gives each non-island row sum one but changes interpretation and can make a nominally symmetric graph asymmetric.
- Areal aggregation creates ecological inference limits and the modifiable areal unit problem (MAUP): relationships may change across boundary systems, scales and periods. Do not transfer area-level associations to individuals; where feasible, test sensitivity across defensible scales/weights and avoid causal claims without a design supporting them.
- Permutation inference assumes an exchangeability null conditional on the method. Spatial dependence, nonstationarity, unequal precision and complex sampling may complicate inference; state the null and limitations. A small p-value does not imply a large or policy-important effect.

## Practical Python workflow
Use a reproducible environment (`geopandas`, `libpysal`, `esda`, `numpy`, `pandas`; `spreg` for spatial regression). A typical areal workflow:

```python
import numpy as np
import geopandas as gpd
from libpysal.weights import Queen, KNN
from esda.moran import Moran, Moran_BV, Moran_Local, Moran_Local_BV

# One record per polygon; clean/validate data before this point.
gdf = gpd.read_file(path).reset_index(drop=True)
assert gdf.crs is not None
assert gdf["unit_id"].is_unique

# Queen contiguity for polygons. Consider Rook/KNN/distance alternatives
# where substantively appropriate, and inspect islands/components.
w = Queen.from_dataframe(gdf)
print("n, islands, components:", w.n, w.islands, w.n_components)
w.transform = "r"  # document and retain the intended transform

x = gdf["socioeconomic_x"].to_numpy(dtype=float)
y = gdf["socioeconomic_y"].to_numpy(dtype=float)
assert len(x) == w.n == len(y)
assert np.isfinite(x).all() and np.isfinite(y).all()

mi = Moran(x, w, permutations=999, seed=12345)
bv_xy = Moran_BV(x, y, w, permutations=999, seed=12345)
local = Moran_Local(x, w, permutations=999, seed=12345)
local_xy = Moran_Local_BV(x, y, w, permutations=999, seed=12345)
```

Check installed PySAL API/version because argument names and outputs can evolve. Save the weights definition, CRS, IDs/order, transformation, permutation count/seed and package versions alongside results. For local inference, construct a results table keyed to the original unit IDs, include statistic, quadrant, raw and adjusted p-values, and map only the corrected significant results when that is the declared rule. Do not join results back by implicit row position after sorting or filtering.

For spatial regression, use `spreg` only after confirming its expected input format and weights alignment; include controls justified by the substantive question, check multicollinearity, functional form, heteroskedasticity, leverage and residual spatial dependence. Use suitable model-selection tests as evidence—not as an automatic model selector—and report specification and diagnostics.

## Interpretation and expected outputs
- Global output should include statistic, null expectation where applicable, p-value/inference method, n, weights and transformation. Interpret direction and magnitude cautiously and discuss sensitivity to weights.
- Local output should include a map/table of significant cluster/outlier classes, local statistics, p-values and multiplicity handling. Insignificant units should remain unclassified, not be forced into a cluster.
- Bivariate results describe spatial cross-association in the stated direction. A positive global result can coexist with local outliers or regional reversals.
- Regression output should include coefficient/impact interpretation, uncertainty, fit, residual spatial diagnostics, model assumptions and sensitivity; a spatial model is not validated simply because a spatial parameter is significant.
- Produce clear maps with units, legend, reference geography, time period, variable definition and a note on significance/correction; avoid red/blue cluster labels without defining what they mean.

### Geographic falsification and alternative explanations

Inspect a high-poverty area adjacent to an apparently high-resource area, a sparse population polygon with an unstable rate, two neighbors separated by a significant physical barrier, and an area with survey/boundary changes where available. Determine whether the association persists under justified population-denominator treatment and realistic neighborhood structures. Check whether the pattern arises from broad urban–rural gradients, missingness, source boundary vintage or composition rather than local interaction. If a result is sensitive to which plausible geographic support or direction is chosen, state that sensitivity as part of the scientific finding; do not claim the statistic identifies a causal link.

## Verification and quality control
1. **Data integrity:** confirm row count/unique IDs, expected joins, valid geometry/CRS, finite values, meaningful denominators, and feature/weights order. Check `w.n == len(gdf)` and explicitly inspect islands/components; do not silently invent neighbors or discard islands.
2. **Weights:** map the graph or neighbor links; inspect degree distribution, isolated units, components and distances; compare at least one defensible alternative specification when conclusions depend on neighborhood definition. Confirm that transform is what the report says.
3. **Statistic sanity:** compare observed Moran I with its expected value/null and inspect a Moran scatterplot. Use permutation p-values for robust exploratory inference when appropriate; set and record a seed. Increase permutations for finer p-value resolution (with P permutations, attainable Monte Carlo p-values are limited by the number of draws and implementation convention). Do not report more precision than justified.
4. **Local testing:** verify quadrant interpretation against signs of focal variable and spatial lag; adjust for multiple tests; map a cluster only when it passes the stated criterion. Test that IDs and labels remain aligned after any sort/join.
5. **Robustness:** rerun under plausible weights, transformations, time/geography choices, and relevant rate treatment; distinguish stable findings from specification-sensitive ones. Examine outlier leverage and missing-data sensitivity.
6. **Regression checks:** test residual spatial autocorrelation using the same declared weights and suitable diagnostics, inspect residual maps/plots and conventional assumptions, and compare plausible specifications. If dependence remains, reconsider the model; do not claim OLS inference is adequate solely from coefficient significance.
7. **Reproducibility:** record input/version provenance, code, CRS, weights and IDs, random seed, statistic/inference options, correction and thresholds. Recompute a small hand-checkable toy example or compare with an independent implementation (e.g., GeoDa) only after matching weights, standardization, permutation settings and quadrant conventions.

## Common failures to prevent
- Treating Pearson correlation as spatial association, or calling univariate Moran’s I a test of association between two variables.
- Using geographic-coordinate distances as linear units; confusing map display CRS with analysis CRS.
- Mismatching the weights row order to attributes; dropping rows after creating weights; failing to align output IDs when joining.
- Assuming Queen/Rook/KNN/distance weights are interchangeable; ignoring islands or disconnected components; row-standardizing without reporting it.
- Calling every significant positive local Moran a hot spot, interpreting a negative global I as a negative socioeconomic relationship, or ignoring local multiple testing.
- Mapping raw small-denominator rates as if equally reliable; smoothing without stating method; mistaking a rate for a count/share.
- Overinterpreting significance as effect size, causation or individual-level evidence; ignoring MAUP, boundary changes, spatial confounding and temporal mismatch.
- Choosing SAR/SEM/GWR solely because a diagnostic is significant, overlooking model theory, endogeneity, impacts, collinearity, or residual dependence.

## Evidence and references
- Anselin, L. (1995), “Local Indicators of Spatial Association—LISA,” *Geographical Analysis* 27(2), 93–115. DOI: https://doi.org/10.1111/j.1538-4632.1995.tb00338.x (local statistics and decomposition of global association).
- Lee, S.-I. (2001), “Developing a bivariate spatial association measure: An integration of Pearson’s r and Moran’s I,” *Journal of Geographical Systems* 3, 369–385. DOI: https://doi.org/10.1007/s10109-001-0063-4 (bivariate spatial association).
- PySAL `esda` API: https://pysal.org/esda/api.html and `Moran_Local` documentation: https://pysal.org/esda/stable/generated/esda.Moran_Local.html
- `libpysal` spatial weights user guide: https://pysal.org/libpysal/stable/user-guide/weights/weights.html and Queen API: https://pysal.org/libpysal/stable/generated/libpysal.weights.Queen.html
- PySAL `spreg` specification tests: https://pysal.org/spreg/notebooks/9_specification_tests.html

Paper-corpus acquisition was unavailable during preparation; citations above are canonical sources and official documentation discovered directly. Verify current APIs against the installed package version.
