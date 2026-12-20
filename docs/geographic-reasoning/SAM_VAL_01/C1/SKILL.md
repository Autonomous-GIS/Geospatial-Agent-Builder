---
name: socioeconomic-spatial-association
description: A practical workflow for measuring, interpreting, and validating spatial associations in socioeconomic data with Python GIS tools.
---

# Socioeconomic Spatial Association with Python GIS

## Purpose

Use this skill to analyze whether socioeconomic characteristics are spatially patterned, whether neighboring places are similar or dissimilar, and whether the spatial distribution of one characteristic is associated with another. It is intended primarily for areal data such as census tracts, districts, municipalities, or service areas.

The skill covers data preparation, spatial weights, global and local statistics, spatial regression considerations, interpretation, and verification. It does **not** treat spatial association as proof of causation.

## When to use

Apply this workflow when a user asks questions such as:

- Are high-poverty areas clustered?
- Do neighboring areas have similar income, unemployment, or access?
- Are high values of one variable located near high or low values of another?
- Where are statistically unusual clusters or spatial outliers?
- Does an ordinary regression leave spatial dependence unexplained?
- How sensitive are observed patterns to the definition of “neighbor”?

Clarify the study area, geographic unit, variables, time period, and intended meaning of “association” before selecting a statistic.

## Core principles

1. **Association is not causation.** Spatial statistics describe patterns under a chosen spatial model; they do not establish a causal mechanism.
2. **Spatial weights encode a hypothesis.** Contiguity, distance, and nearest-neighbor weights represent different definitions of neighborhood and can yield different results.
3. **Geographic units matter.** Results may change when boundaries or aggregation levels change (the modifiable areal unit problem, or MAUP).
4. **Rates and counts answer different questions.** Counts often reflect population size; rates require appropriate denominators and careful treatment of small populations.
5. **Align data and weights exactly.** A correctly computed statistic on misordered observations is still wrong.
6. **Local tests create many comparisons.** Account for multiple testing and avoid presenting every nominally significant area as a discovery.
7. **Check the map and the data.** Geometry, joins, missing values, islands, and outliers can dominate results.

## Analysis decision guide

| Question | Suitable method | Main interpretation |
|---|---|---|
| Is one variable spatially clustered overall? | Global Moran’s I | Overall positive or negative spatial autocorrelation |
| Where are clusters and spatial outliers? | Local Moran’s I (LISA) | Local high-high, low-low, high-low, or low-high patterns |
| Are high/low values surrounded by high/low values? | Getis–Ord Gi* | Local hot spots and cold spots |
| Is variable X associated with values of Y in neighboring areas? | Bivariate Moran’s I / local bivariate Moran | Cross-variable spatial association; direction matters |
| Does a relationship persist after covariate adjustment? | Regression, then spatial diagnostics | Conditional association under a specified model |
| Does the outcome depend on neighboring outcomes or spatial processes? | Spatial lag/error/Durbin models | Model-based spatial dependence; requires explicit assumptions |

Do not select a method solely because it is available in a library. Match the statistic to the question.

## Recommended workflow

### 1. Define the estimand and unit of analysis

Record:

- Geographic unit and boundary vintage.
- Study period and whether variables are cross-sectional or longitudinal.
- Whether each variable is a count, rate, proportion, index, or continuous measure.
- Whether the question is descriptive, cross-variable, or model-based.
- The population or exposure used as a denominator.
- The intended definition of neighborhood.

For rates, identify the denominator and its source. A rate based on a small denominator may be unstable; consider uncertainty intervals, appropriate smoothing, or a model-based rate estimate rather than treating every raw rate as equally reliable.

### 2. Load, inspect, and validate spatial data

Use `geopandas` for vector data. Check:

- Coordinate reference system (CRS).
- Unique, non-null geographic identifiers.
- Valid geometries and duplicate features.
- Nulls, non-finite values, and unexpected ranges.
- Whether the socioeconomic data and geometries refer to the same boundary vintage.
- Whether a join is one-to-one, one-to-many, or many-to-one.

A spatial join or tabular join should not silently change the number of geographic units. Verify row counts and unmatched identifiers before analysis.

```python
import geopandas as gpd
import pandas as pd
import numpy as np

gdf = gpd.read_file("areas.gpkg")
data = pd.read_csv("socioeconomic.csv")

assert "unit_id" in gdf.columns
assert gdf["unit_id"].notna().all()
assert gdf["unit_id"].is_unique
assert data["unit_id"].notna().all()
assert data["unit_id"].is_unique

gdf = gdf.merge(data, on="unit_id", how="left", validate="one_to_one")
```

If geometries need repair, document the repair and compare geometry counts, area, and validity before and after. Do not repair or drop features without recording the impact.

### 3. Choose and document spatial weights

A spatial weights matrix \(W\) specifies which areas influence or are neighbors of each area. It is part of the analysis, not a neutral technical detail.

Common choices:

- **Queen contiguity:** polygons are neighbors if they share an edge or vertex. Often appropriate when any touching is meaningful.
- **Rook contiguity:** polygons are neighbors only if they share an edge. Useful when point-touching polygons should not count.
- **Distance band:** neighbors are within a chosen distance. Use a meaningful projected CRS and explain the distance threshold.
- **K-nearest neighbors (KNN):** each area is connected to its \(k\) nearest areas. Useful when contiguity creates isolated areas or coverage is uneven, but it forces a specified number of neighbors.
- **Network weights:** use when travel or service networks are substantively more relevant than geometric proximity.

For polygons, contiguity is a common starting point. For points or distance-based weights, project the data to an appropriate metric CRS before calculating distances. Do not calculate planar distances in longitude/latitude coordinates.

Row-standardized weights set each non-island row to sum to one. This makes a spatial lag interpretable as a weighted neighborhood average, but it changes the weighting structure and has consequences for interpretation. State whether weights are binary or row-standardized.

#### Islands and disconnected components

An island has no neighbors under the selected weights. This may be a legitimate geographic feature or a modeling problem. Inspect `w.islands` and connected components. Decide whether to:

- retain the island and use a method that handles it appropriately;
- define a substantively justified alternative connection;
- use another weights scheme; or
- exclude it with an explicit explanation and sensitivity analysis.

Do not silently assign arbitrary neighbors or drop islands.

### 4. Prepare variables for analysis

- Use numeric, finite values.
- Investigate missingness and outliers before excluding observations.
- Use a clearly defined denominator for rates.
- For skewed counts, consider a model suited to counts or a defensible transformation; do not assume a log transform resolves population exposure.
- Standardize variables when required by a statistic or when comparing scales, and record how.
- Preserve original values for maps and reporting.

A spatial lag of a standardized variable is not the same as a spatially lagged raw count or rate. Explain which is used.

### 5. Compute global spatial association

Global Moran’s I assesses whether similar values tend to occur near one another under the selected weights. Conceptually,

\[
I = \frac{n}{S_0}
\frac{\sum_i\sum_j w_{ij}(x_i-\bar{x})(x_j-\bar{x})}
{\sum_i(x_i-\bar{x})^2},
\qquad
S_0=\sum_i\sum_j w_{ij}.
\]

Interpretation:

- Positive I: similar values tend to be near one another.
- Negative I: dissimilar values tend to be near one another.
- A value near the null expectation does not by itself establish that the map is random.
- The permutation or reference distribution is essential for assessing evidence against the null.

Use a permutation test where appropriate, report the number of permutations, and set a random seed for reproducibility. Report the statistic, the reference method, the p-value (or pseudo-p-value), and the weights specification. Avoid interpreting the magnitude as a percentage of variance explained.

### 6. Locate local patterns

Local Moran’s I (LISA) identifies local clusters and spatial outliers relative to the selected weights:

- **High–High (HH):** high value surrounded by high values.
- **Low–Low (LL):** low value surrounded by low values.
- **High–Low (HL):** high value surrounded by low values.
- **Low–High (LH):** low value surrounded by high values.

A local cluster classification is conditional on the variable, weights, and local test. It is not a statement that an area is inherently a “hot spot” in every sense.

For Getis–Ord Gi*, high positive standardized values typically indicate local concentrations of high values and low negative values indicate concentrations of low values. Gi* and LISA answer different questions; do not use their labels interchangeably.

For local tests:

- Apply a multiple-testing procedure or clearly label unadjusted results as exploratory.
- Report the correction method and its implications.
- Map only areas meeting the chosen significance criterion, while preserving the cluster type.
- Consider the stability of results across plausible weights and variable definitions.
- Avoid treating isolated significant areas as robust findings without sensitivity checks.

### 7. Assess cross-variable spatial association

Bivariate spatial association asks whether a value of \(X\) at area \(i\) is associated with values of \(Y\) in neighboring areas, or vice versa. This is directional: “X associated with neighboring Y” is not necessarily equivalent to “Y associated with neighboring X.”

Use a bivariate Moran statistic or an explicit spatial-lag correlation only when this matches the research question. Document:

- Which variable is measured at the focal area.
- Which variable is spatially lagged.
- Whether variables are standardized.
- The weights and permutation procedure.
- Whether the analysis is descriptive or adjusted for covariates.

A correlation between \(X_i\) and a spatial lag of \(Y\) is not automatically a regression coefficient, causal effect, or independent association. For covariate-adjusted questions, use a suitable regression model and diagnose its spatial residual structure.

### 8. Consider regression only when the question requires adjustment

Use ordinary regression when the target is an adjusted association and its assumptions are plausible. Then examine residuals for spatial autocorrelation. If substantial spatial structure remains, consider whether it reflects omitted variables, spatially structured measurement, or a process that requires a spatial model.

Common spatial regression forms include:

- **Spatial lag model:** neighboring outcomes enter through a spatial lag; appropriate only under a defensible outcome-interaction model.
- **Spatial error model:** spatial dependence is represented in the error process; appropriate when unobserved influences are spatially correlated.
- **Spatial Durbin model:** includes spatial lags of the outcome and covariates; can represent broader spillover structures.

Use a library such as `spreg` when its model assumptions and diagnostics fit the question. Do not choose a model solely from a diagnostic p-value. For spatial lag and Durbin models, distinguish direct, indirect, and total impacts; coefficients alone are generally not the full interpretation. Include relevant confounders, exposure terms, and uncertainty. Spatial regression does not automatically solve endogeneity or establish causality.

## Python implementation pattern

The following example computes global and local univariate Moran statistics using `geopandas`, `libpysal`, and `esda`. Pin package versions in production workflows because APIs and defaults can change.

```python
import numpy as np
import geopandas as gpd
from libpysal.weights import Queen
from esda import Moran, Moran_Local

# One row per area; unit_id must be stable and unique.
value_col = "poverty_rate"
id_col = "unit_id"

assert gdf[id_col].notna().all()
assert gdf[id_col].is_unique

# Use only observations valid for this analysis, and record exclusions.
analysis = gdf.loc[
    gdf[value_col].notna()
    & np.isfinite(gdf[value_col].astype(float))
].copy()

# Construct weights for exactly the analyzed areas.
w = Queen.from_dataframe(analysis, ids=analysis[id_col].tolist())

# Explicitly align rows to the weights object's ID order.
analysis = analysis.set_index(id_col).loc[w.id_order].copy()
y = analysis[value_col].astype(float).to_numpy()

# Inspect islands before proceeding; do not silently ignore them.
print("Number of areas:", len(analysis))
print("Number of islands:", len(w.islands))
print("Island IDs:", w.islands)

# Row-standardize only if this is the chosen specification.
w.transform = "r"

# Reproducible permutation tests.
np.random.seed(2025)
global_moran = Moran(y, w, permutations=999)

local_moran = Moran_Local(
    y,
    w,
    permutations=999,
    seed=2025,
    n_jobs=1,
)

analysis["local_I"] = local_moran.Is
analysis["local_q"] = local_moran.q
analysis["local_p_sim"] = local_moran.p_sim

print("Global Moran's I:", global_moran.I)
print("Permutation pseudo-p:", global_moran.p_sim)
print("Expected I under null:", global_moran.EI)
```

The local quadrant codes in common `esda` usage are:

- `1`: HH
- `2`: LH
- `3`: LL
- `4`: HL

Verify this mapping against the installed package version and settings before assigning labels. Local significance can be adjusted, for example with a false-discovery-rate procedure, but the correction and threshold must be reported. Keep the raw permutation p-values for auditability.

For alternative weights, construct a new weights object from the same analyzed areas, re-align the observations, and rerun the analysis. Do not reuse a weights object whose IDs or ordering no longer match the data.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Using longitude/latitude for planar distances | Distances and thresholds are distorted | Reproject to a suitable metric CRS |
| Misaligned values and weights | Produces invalid statistics without necessarily raising an error | Match observations to `w.id_order` explicitly |
| Mixing boundary vintages or codes | Creates false joins and misleading spatial patterns | Verify identifiers, vintage, and join cardinality |
| Treating counts as rates | Large populations can appear as hotspots simply because they contain more people | Choose counts or rates based on the question; use exposure-aware models where needed |
| Ignoring small denominators | Rates may be volatile and misleading | Assess denominator size and uncertainty; consider appropriate smoothing or modeling |
| Ignoring islands or disconnected components | Results and inference may change or fail | Inspect, justify treatment, and report sensitivity |
| Applying a contiguity matrix without checking geometry | Invalid or multipart geometries can alter neighbor relationships | Validate geometries and inspect neighbor counts and maps |
| Calling bivariate Moran “correlation” without specifying direction | Conceals which variable is spatially lagged | State the focal variable, lagged variable, and weights |
| Treating a significant global statistic as proof every area clusters | Global and local questions differ | Use appropriate local methods and correct for multiple testing |
| Treating local p-values as independent discoveries | Many tests inflate false positives | Use a stated multiple-testing approach and report exploratory status |
| Interpreting a spatial association as causal | Confounding, selection, and ecological bias remain | Use cautious language; design a causal analysis if warranted |
| Choosing a weights scheme after seeing the preferred result | Encourages result-driven analysis | State a primary weights hypothesis and perform transparent sensitivity analyses |
| Mapping only significant areas without context | Hides nonsignificant areas and instability | Show the full study area, significance mask, and cluster categories |
| Reporting a p-value without the statistic and model | Results are not reproducible or interpretable | Report statistic, weights, transformations, permutation settings, and sample |

## Assumptions and limitations to state

Depending on the method, assumptions may include:

- The chosen geographic units and boundaries meaningfully represent the study process.
- The weights matrix reasonably represents spatial interaction or proximity.
- Observations and joins are correctly defined.
- The variable is measured comparably across areas and time.
- Permutation inference is appropriate for the null hypothesis and data structure.
- Local findings are interpreted with multiple testing and uncertainty in mind.
- Areal results describe areas, not individuals. This is the ecological inference limitation.
- Spatial dependence can arise from many mechanisms, including shared context, sorting, spillovers, measurement, and omitted variables.

For repeated time periods, do not treat repeated observations as independent cross-sectional units without considering temporal dependence and changing boundaries. Use methods designed for panel or spatiotemporal data when the question requires them.

## Verification and quality assurance

Before accepting results, verify all of the following:

### Data and geometry

- The number of analyzed areas matches the documented inclusion and exclusion rules.
- IDs are unique and the merge has the expected cardinality.
- Missing and non-finite values are accounted for.
- The CRS is appropriate for the operations performed.
- Geometry validity, multipart features, duplicates, and boundary vintage are reviewed.
- The selected variable has plausible values and a documented denominator if it is a rate.

### Weights

- The number of weights IDs equals the number of analyzed areas, or any discrepancy is explained.
- Every observation is aligned to the correct weights ID.
- Neighbor-count distribution, islands, and connected components are inspected.
- The weights definition, distance units or contiguity rule, and transformation are recorded.
- A map or diagnostic table confirms that connections are geographically plausible.

### Statistics and inference

- The expected statistic and reference distribution are reported.
- Permutation count and random seed are recorded.
- Local significance handling and multiple-testing correction are stated.
- The local quadrant coding has been checked for the installed software version.
- Results are compared across at least one plausible alternative weights specification when the substantive conclusion depends on neighborhood definition.
- Extreme values and influential observations are investigated.

### Outputs and reproducibility

- Maps distinguish cluster type from statistical significance.
- A nonsignificant result is not presented as evidence of no spatial relationship without considering power and specification.
- Tables include the statistic, p-value, sample size, weights definition, and test settings.
- Software versions, input sources, processing steps, exclusions, and output files are recorded.
- Rerunning the workflow with the documented inputs and seed reproduces the reported values within expected software-version limits.

## Expected deliverables

A complete analysis typically produces:

1. A concise description of the research question, geographic unit, and variables.
2. A data-quality and exclusions summary.
3. A documented weights specification, including islands and neighbor diagnostics.
4. Global statistic results with inference settings.
5. Local cluster or hot-spot maps and a multiple-testing explanation, if local analysis is requested.
6. Sensitivity results for plausible alternative weights or variable definitions.
7. A limitations statement addressing MAUP, ecological inference, measurement, and non-causal interpretation.
8. Reproducible code and a record of input and software versions.

## Reporting language

Prefer:

> “Under row-standardized Queen contiguity weights, the observed poverty rate showed positive global spatial autocorrelation. Local results indicate areas classified as high–high or low–low under the specified permutation test; these findings are sensitive to the definition of neighborhood and are descriptive rather than causal.”

Avoid:

> “Poverty causes neighboring areas to be poor.”

Avoid declaring a “hot spot” without specifying the statistic, threshold, weights, and whether the result is local or global.