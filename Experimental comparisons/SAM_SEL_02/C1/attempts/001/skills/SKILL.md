# Spatial Association Analysis with Python GIS

## Purpose

Use this skill to plan, implement, interpret, and verify analyses of spatial association in georeferenced data. It covers spatial autocorrelation within one variable, association between variables across space, local cluster and hotspot detection, and categorical or point-pattern alternatives.

The goal is to produce reproducible statistical results whose interpretation matches the data, spatial weights, null hypothesis, and geographic scale.

## Core principles

1. **Association is not causation.** Spatial clustering or spatial cross-association does not establish a causal relationship.
2. **The spatial weights matrix is part of the model.** State how neighbors are defined, how weights are transformed, and how islands or disconnected components are handled.
3. **Global and local questions differ.** A global statistic summarizes an overall pattern; local statistics identify locations that contribute to or depart from that pattern.
4. **Scale and zoning matter.** Results can change with the study boundary, spatial unit, resolution, and weights definition. Assess sensitivity when findings matter.
5. **Check data alignment before calculating anything.** Geometry order, attribute order, and weights-matrix order must refer to the same observations.
6. **Treat local significance carefully.** Testing many locations creates a multiple-testing problem. Apply and report a correction or clearly label unadjusted results as exploratory.
7. **Use a suitable coordinate reference system.** Distance-based weights and area calculations require appropriate projected coordinates, not longitude and latitude.

## Choose the method for the question

| Question | Suitable methods | Typical interpretation |
|---|---|---|
| Is one numeric variable spatially clustered overall? | Global Moran’s I; Geary’s C | Overall positive or negative spatial autocorrelation |
| Where are similar or dissimilar values locally clustered? | Local Moran’s I (LISA) | High-high, low-low, high-low, or low-high locations |
| Where are high or low values concentrated? | Getis–Ord Gi* | Statistically unusual local concentrations of high or low values |
| Are two numeric variables associated across space? | Bivariate Moran’s I; local bivariate Moran, where appropriate | Association between a variable at locations and another variable in neighboring locations; confirm the library’s argument convention |
| Are neighboring areas similar in a categorical variable? | Join-count statistics | Clustering or dispersion of category adjacencies |
| Are two types of events spatially associated as point patterns? | Cross-K, cross-pair correlation, or related point-process methods | Association between event types over distance, subject to point-process assumptions |
| Does a spatially patterned outcome relate to predictors after accounting for spatial dependence? | Spatial regression or related models | A modeling question, not a substitute for a spatial-association test |

Use ordinary Pearson or Spearman correlation as a non-spatial baseline when useful, but do not mistake it for a test of spatial association.

## Key concepts

### Spatial weights

A spatial weights matrix \(W\) encodes which observations are neighbors and how strongly they contribute to each other’s spatial lag. Common definitions include:

- **Contiguity:** Queen (shared edge or vertex) or Rook (shared edge) for polygon adjacency.
- **Distance band:** Neighbors within a distance threshold.
- **K-nearest neighbors (KNN):** A fixed number of nearest neighbors for each observation.
- **Kernel weights:** Influence decreases with distance.
- **Network weights:** Neighbors are defined by connectivity along a transport or other network.

A spatial lag is a weighted combination of neighboring values, often written \(Wy\). Row-standardized weights make each non-island row sum to one, so a lag can be interpreted as a weighted neighboring average. Other transformations imply different interpretations.

Weights are not interchangeable: changing the definition can change the statistic and its significance. KNN weights can be asymmetric; contiguity weights can leave isolated polygons. Document the choice and check its implications.

### Global Moran’s I

Moran’s I measures the association between a variable and its spatial lag. Positive values generally indicate that similar values tend to be neighbors; negative values generally indicate that dissimilar values tend to be neighbors. The null expectation under common randomization assumptions is often near \(-1/(n-1)\), not necessarily exactly zero.

Moran’s I is not a simple correlation coefficient with a universal interpretation across weights definitions. Report the statistic, inference method, weights specification, and sample size.

### Geary’s C

Geary’s C compares differences between neighboring values. Values below one commonly indicate positive spatial autocorrelation; values above one commonly indicate negative spatial autocorrelation. It is often more sensitive to local differences than Moran’s I. Use it as a complementary measure, not as a direct replacement with identical interpretation.

### Local Moran’s I (LISA)

Local Moran statistics identify local spatial association and spatial outliers. A common quadrant classification, when variables are standardized, is:

- **High-high (HH):** High value among high neighbors.
- **Low-low (LL):** Low value among low neighbors.
- **High-low (HL):** High value among low neighbors; a spatial outlier.
- **Low-high (LH):** Low value among high neighbors; a spatial outlier.

A quadrant is not itself evidence of statistical significance. Classify locations as meaningful clusters or outliers only after considering local inference and multiple testing.

### Getis–Ord Gi*

Gi* identifies local concentrations of high or low values. It is useful for hotspot analysis, but its result depends on the neighborhood definition and on whether the statistic includes the focal observation. In PySAL, `star=True` requests the Gi* form; make that choice explicit. A high or low statistic is not automatically significant.

### Bivariate spatial association

Bivariate spatial association asks whether values of one variable are associated with values of another variable at neighboring locations. It is not the same question as ordinary correlation between the two variables at the same locations. State which variable is focal and which is spatially lagged. Check the library’s documented argument order and formula before interpreting a result.

### Categorical and point data

For categorical polygon data, join-count methods evaluate category adjacencies; numeric Moran statistics are generally not appropriate for arbitrary category codes. For point events, use point-pattern methods such as cross-K only when their assumptions and observation window are suitable. The areal weights and polygon-based workflows below do not automatically apply to point patterns.

## Recommended workflow

1. **Define the question and observational unit.** Decide whether the analysis concerns a global pattern, local clusters, hotspots, cross-variable association, categorical adjacency, or point-pattern interaction.
2. **Inspect the data.** Check geometry type, duplicates, missing values, invalid geometries, sample size, variable distributions, and whether the data are counts, rates, or continuous measurements.
3. **Prepare the geographic data.** Choose a suitable projected CRS for distance-based work. Confirm that polygon boundaries, study-area coverage, and spatial units are appropriate.
4. **Select and justify spatial weights.** State the rule, distance threshold or neighbor count, weight transformation, and treatment of islands.
5. **Align observations and weights.** Build weights from the exact analysis rows and preserve their order. Do not remove rows after constructing weights without rebuilding or correctly subsetting the weights.
6. **Calculate descriptive and global statistics.** Inspect the distribution and map the variable, then calculate an appropriate global statistic and its inferential result.
7. **Calculate local statistics only when warranted.** Use local methods to identify candidate clusters or outliers, address multiple testing, and map only clearly defined results.
8. **Test sensitivity.** Where important, repeat the analysis with reasonable alternative weights or scales. Explain whether conclusions are stable.
9. **Report and verify.** Include the statistic, inference method, weights definition, data preparation, assumptions, limitations, and checks performed.

## Python implementation

### Common libraries

Typical tools include:

- `geopandas` for vector data and CRS management.
- `libpysal` for spatial weights.
- `esda` for spatial association statistics.
- `numpy` and `pandas` for data handling.
- `statsmodels` for multiple-testing adjustments.
- `matplotlib` or `splot` for visualization.

Install the required packages in the active environment, and record package versions for reproducible work. PySAL APIs can change between versions; check the installed version’s documentation when an argument or result name differs.

### Prepare data and construct weights

The following example uses polygon contiguity weights. It resets the index so the row order used by the weights matches the row order used by the numeric array.

```python
import numpy as np
import geopandas as gpd
from libpysal.weights import Queen

gdf = gpd.read_file("areas.gpkg")

value_col = "value"

# Keep only valid geometries and finite values required by this analysis.
gdf = gdf.loc[
    gdf.geometry.notna()
    & gdf[value_col].notna()
].copy()

values = gdf[value_col].to_numpy(dtype=float)
gdf = gdf.loc[np.isfinite(values)].copy()

# Reset the index before building weights so row order is explicit.
gdf = gdf.reset_index(drop=True)
values = gdf[value_col].to_numpy(dtype=float)

if len(gdf) < 3:
    raise ValueError("Too few observations for a meaningful spatial analysis.")

if not gdf.geometry.is_valid.all():
    raise ValueError(
        "Invalid geometries found. Inspect and repair them before building weights."
    )

w = Queen.from_dataframe(gdf)
```

Check the weights before analysis:

```python
print("Observations:", w.n)
print("Islands:", w.islands)
print("Connected components:", w.n_components)
print("Neighbor counts:", w.cardinalities)

if w.n != len(gdf):
    raise ValueError("Weights and data have different numbers of observations.")
```

If there are islands, do not silently ignore them. Options include using a justified alternative weights definition, adding nearest-neighbor links where substantively appropriate, or analyzing a documented connected subset. Each choice changes the analysis and should be reported.

For row-standardized weights:

```python
w.transform = "r"
```

Choose a different transformation only when justified. For distance-based weights, reproject the data into a CRS with appropriate units before calculating distances. Avoid using raw longitude and latitude as planar distance coordinates.

### Global Moran’s I

```python
from esda import Moran

moran = Moran(values, w, permutations=999)

print("Moran's I:", moran.I)
print("Expected I:", moran.EI)
print("Permutation pseudo-p:", moran.p_sim)
```

Interpret `p_sim` as the permutation-based inference reported by the installed `esda` version. Report the number of permutations and the inference method. A statistically significant result indicates evidence against the specified null under the chosen weights and permutation procedure; it does not identify where clustering occurs or establish a cause.

### Local Moran’s I and multiple testing

```python
from esda import Moran_Local
from statsmodels.stats.multitest import multipletests

lisa = Moran_Local(values, w, permutations=999)

# Use a multiple-testing correction across local tests.
p = np.asarray(lisa.p_sim)
reject, p_adj, _, _ = multipletests(
    p,
    alpha=0.05,
    method="fdr_bh",
)

# In the common PySAL quadrant coding:
# 1=HH, 2=LH, 3=LL, 4=HL.
quadrant_names = {
    1: "HH",
    2: "LH",
    3: "LL",
    4: "HL",
}

gdf["lisa_I"] = lisa.Is
gdf["lisa_p_sim"] = p
gdf["lisa_p_fdr"] = p_adj
gdf["lisa_significant_fdr"] = reject
gdf["lisa_quadrant"] = lisa.q
gdf["lisa_cluster"] = [
    quadrant_names.get(int(q), "unclassified") if sig else "not significant"
    for q, sig in zip(lisa.q, reject)
]
```

Confirm the quadrant coding in the installed `esda` version before using labels. Local pseudo-p-values can be coarse when the number of permutations is small. Increasing permutations improves resolution but does not remove the need to address multiple testing.

The Benjamini–Hochberg procedure controls the false discovery rate under its applicable assumptions. Other corrections may be appropriate for a particular analysis. State which correction was used and whether reported p-values are adjusted.

### Getis–Ord Gi*

```python
from esda import G_Local

gi = G_Local(values, w, star=True, permutations=999)

gdf["gi_z"] = gi.Zs
gdf["gi_p_sim"] = gi.p_sim
```

Interpret the sign and significance of Gi* using the specific implementation’s documentation. As with local Moran statistics, correct for multiple local tests when making inferential claims across many locations. Verify that the weights and `star` setting match the intended definition.

### Bivariate Moran’s I

A common PySAL implementation is:

```python
from esda import Moran_BV

x = gdf["variable_x"].to_numpy(dtype=float)
y = gdf["variable_y"].to_numpy(dtype=float)

if not (np.isfinite(x).all() and np.isfinite(y).all()):
    raise ValueError("Bivariate analysis requires aligned finite values.")

biv = Moran_BV(x, y, w, permutations=999)

print("Bivariate Moran's I:", biv.I)
print("Permutation pseudo-p:", biv.p_sim)
```

Before interpreting this result, verify the installed version’s documented formula and argument order. In a bivariate spatial statistic, the distinction between “variable at the focal location” and “variable in neighboring locations” matters. Standardize and explain that direction in the report; reversing the variables can change the question.

### Save results

```python
gdf.to_file("spatial_association_results.gpkg", driver="GPKG")
```

Save the analysis script or notebook, source-data reference, CRS, weights configuration, package versions, permutation count, and any random seed used. If reproducibility matters and the installed API supports it, set and record the permutation seed.

## Assumptions and limitations

- **Permutation inference:** Permutation tests rely on a specified null and a valid exchangeability scheme for the data. Spatial dependence, stratification, sampling design, or covariates may make unrestricted permutations inappropriate.
- **Weights are a modeling decision:** Contiguity, distance bands, KNN, and other definitions encode different notions of proximity. Statistical significance is conditional on that choice.
- **Unit and boundary effects:** Results may change with aggregation, zoning, study boundaries, or spatial resolution (the modifiable areal unit problem).
- **Distribution and data type:** Counts, rates, skewed values, and extreme outliers may require transformation, normalization, or a method suited to that data type. Rates with very different denominators may need particular care.
- **Local testing:** Local statistics create many simultaneous tests. Unadjusted local significance can overstate evidence.
- **No causal interpretation:** Spatial association alone does not establish direction, mechanism, or causal effect.
- **Observation process:** Missing areas, uneven sampling, changing reporting practices, and incomplete boundaries can create apparent patterns.
- **Geometry quality:** Invalid or mismatched polygons can corrupt contiguity definitions. Overlaps, gaps, multipart features, and sliver polygons should be inspected.

## Common errors and remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Constructing weights before filtering missing observations | Data rows no longer align with weights | Filter first, reset the index if useful, then rebuild weights |
| Assuming array order matches weights order | Statistics may be calculated for the wrong locations | Build both from the same ordered GeoDataFrame and validate `w.n` |
| Using longitude and latitude for distance thresholds | Distances are angular, not suitable planar distances | Reproject to an appropriate projected CRS |
| Ignoring islands or disconnected components | Some observations have no neighbors or belong to separate graph components | Inspect them and choose a justified treatment; document it |
| Treating a non-significant global result as proof of no local pattern | Opposing local patterns can cancel in a global summary | Use local analysis only when justified and report its multiple-testing treatment |
| Calling every significant LISA location a “hotspot” | LISA identifies local association, including low-low and outlier patterns | Use quadrant labels and distinguish LISA clusters from Gi* hotspots |
| Mapping local quadrants without significance filtering | Visual clusters may include locations with weak evidence | Map significance-filtered classes and show how filtering was done |
| Reporting only a p-value | The effect, method, weights, and scale remain unknown | Report statistic, sample size, weights, inference method, and permutations |
| Treating correlation as causation | Confounding and spatial structure can explain association | Use causal language only with an appropriate causal design |
| Using arbitrary integer codes in Moran’s I for categories | Numeric ordering of codes is meaningless | Use categorical association methods such as join-count statistics |
| Using too few permutations for local testing | Pseudo-p-values may be too coarse | Increase permutations and document the resolution and computation |
| Repairing geometries without recording it | Repair can change topology and neighbors | Record the repair operation and inspect resulting geometries |

## Verification and quality assurance

Before accepting results, verify the following:

### Data and geometry

- The analysis rows have no unintended missing or non-finite values.
- Each feature represents the intended observational unit.
- Geometries are valid and have the expected type.
- The CRS is appropriate for distance calculations and is recorded.
- Any geometry repair, dissolve, aggregation, or filtering is documented.

### Weights and alignment

- The weights count equals the number of analysis observations.
- The weights were built from the same row order as the data array.
- Islands, neighbor counts, and connected components are inspected.
- The weights definition and transformation match the research question.
- Distance units and thresholds are meaningful if distance-based weights are used.
- The effect of plausible alternative weights is assessed when conclusions are consequential.

### Statistical results

- Statistic, expected value where available, permutation count, and p-value field are recorded.
- Global and local questions are not conflated.
- Local inference includes a stated multiple-testing approach.
- Local quadrant or Gi* interpretation matches the installed library documentation.
- Bivariate variable direction and argument order have been confirmed.
- Results are not described causally without an appropriate design.

### Reproducibility and sanity checks

- Re-run the analysis from a clean process and confirm results reproduce.
- Record versions of Python, `geopandas`, `libpysal`, and `esda`.
- Where supported, set a random seed and record it.
- Check that maps and tables use the same filtered observations.
- Compare with a simple plot of the variable and, where useful, its spatial lag.
- For a test fixture or teaching example, use known synthetic patterns: random values, a clear high-value cluster, and alternating neighboring values. Confirm that the analysis behaves qualitatively as expected. Do not use synthetic checks as a substitute for validating real-data assumptions.

## Reporting template

> We tested **[question]** for **[variable(s)]** across **[observational unit and study area]** using **[statistic]**. Spatial weights were defined as **[rule, parameters, transformation]**; **[number]** islands and **[number]** connected components were observed and handled by **[method]**. Inference used **[permutation or other method]** with **[number]** permutations. The result was **[statistic and inferential result]**. Local results, where applicable, were classified as **[method]** and adjusted for multiple testing using **[correction]**. Findings are conditional on the study scale and weights definition and indicate spatial association, not causation. We assessed sensitivity to **[alternative weights, scale, or other choices]** and found **[summary]**.