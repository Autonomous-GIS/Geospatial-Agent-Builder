# Python GIS: spatial autocorrelation analysis

## Purpose and scope

Use this guide to plan and verify exploratory spatial autocorrelation in Python, primarily global Moran's I and local Moran/LISA. Inputs may be georeferenced observations, polygons, or raster-derived units. The future question, variable, support, study area, and installed package versions are unspecified: inspect them; do not assume a universal workflow or threshold. This is not causal analysis, spatial regression, geostatistical prediction, or a substitute for a domain-specific sampling design.

## Geographic interaction determines the neighborhood model

**Spatial autocorrelation is evidence about relationships among *defined geographic observations* under a specified interaction model, not a property that Moran's I can identify without context.** Formulate how and why places might interact before choosing a weights matrix, transform or null test.

Define the underlying phenomenon and whether observations are census rates, physical measurements, event counts, study samples or derived predictions. Confirm the population/exposure denominator, time and spatial support; adjacent census polygons can differ greatly in population and sampled reliability. Ask whether hypothesized interaction follows shared boundaries, transport or river networks, wind/current direction, continuous distance or a social process. Queen adjacency, rook adjacency, K-nearest neighbors and a distance band represent different hypotheses and are not interchangeable conveniences.

Choose weights, scale and direction to reflect that process and assess whether artificial geography edges, islands, disjoint networks or irregular polygons make relationships misleading. A KNN link across a river or mountain barrier may be computationally valid but scientifically inappropriate. Separate **global association**, **local clusters**, **spatial outliers**, **spatial trend** and **causal explanation**. Spatial clustering of values may reflect broad-scale trend, variable construction or reporting support rather than local contagion.

Define an inferential null and permutation scheme compatible with the study design, address local multiple testing and uncertainty, and compare a few plausible geographic weights/scale scenarios where conclusions depend on them. **Decision record:** geographic process, observation support, candidate interaction models, chosen weights and edge/island policy, statistical null, sensitivity and interpretation limits.

## Core concepts and decisions

Spatial autocorrelation asks whether values associated with nearby locations are more alike (positive association), less alike (negative association), or no more alike than a stated reference/null. The statistic is conditional on a spatial weights structure **W**: a formal encoding of which locations count as neighbors and how strongly. W is a modeling choice, not a neutral property of the data. A global result summarizes a whole study area; local statistics expose heterogeneous contributions and possible local clusters/outliers. Neither determines a causal mechanism.

### 1. Establish valid analysis units and values

- Define the observational support and unit (point, areal unit, raster cell/aggregated zone), study boundary, time slice, target variable, and substantive question. Is it a continuous/count/rate/binary measure? Is the question about similar values clustering, local high/low pockets, or concentration of high values?
- For rates, examine denominators, exposure, instability in small populations, and whether age/size standardization or defensible smoothing is needed before the spatial test. Do not treat raw counts and rates as interchangeable. Transformations, detrending, covariate adjustment, or aggregation alter the estimand and should be justified and reported.
- Check finite nonmissing values, duplicates, unique stable IDs, geometry validity, CRS, coordinate units, and alignment of every row of y with the corresponding W ID. Reproject to an appropriate projected CRS for planar distance operations; degrees are not meters. Do not silently drop null rows after weights creation: rebuild/reindex weights to exactly the analyzed units and document excluded units.
- Map and inspect distribution/outliers before testing. Spatial trends, boundaries, uneven sampling/coverage, ecological aggregation and the modifiable areal unit problem (MAUP) can shape a statistic. Report the support and consider alternative defensible scales or specifications where relevant.

### 2. Choose and audit spatial weights

Select neighborhood semantics from the process and geometry, not solely convenience:

- **Polygon contiguity:** `libpysal.weights.Queen.from_dataframe(gdf, ids=...)` treats shared vertices as neighbors; `Rook` requires shared edges. Queen is more inclusive. Choose based on plausible interaction and topology; inspect slivers, gaps, multipart features and nonplanar adjacency.
- **Points/distance interaction:** `KNN.from_dataframe` guarantees a specified neighbor count (but may be asymmetric; ties and varying physical distances matter); `DistanceBand.from_dataframe` models a distance cutoff and can leave isolates. Use projected units or an intentional geodesic metric. A threshold should have substantive rationale and be checked for islands and components. Fixed distance and KNN encode different assumptions, not interchangeable defaults.
- **Weights/transformation:** Binary weights mean neighbor inclusion; row-standardized weights (`w.transform = "r"`) give each non-island row total weight 1 and often make spatial lags comparable as neighbor averages. This changes the statistic and interpretation; it is not automatically superior. Preserve/document the original graph and transformation used.
- Check `w.n`, `w.id_order`, `w.neighbors`, `w.islands`, cardinalities (including min/mean/max), components, symmetry/directedness, and a map/edge plot. Islands/disconnected components are not just warnings: resolve only through a defensible rule (e.g., a justified nearest-neighbor link), or retain and report them with a method that handles them. Never connect islands arbitrarily just to suppress a warning. Ensure y order follows `w.id_order` exactly.
- Sensitivity-check plausible alternatives (e.g., Queen vs Rook, a justified distance band vs KNN; binary vs row-standardized). If conclusions change, report that dependence rather than selecting the preferred result post hoc.

### 3. Select a statistic for the question

**Global Moran's I** is a general test/summary of linear spatial association in a numeric variable. It is based on cross-products of deviations from the mean weighted by W, with normalization by overall variance and total weights. Positive I commonly indicates neighboring similar values; negative I indicates neighboring dissimilar values; near-null indicates little global linear association under the specified setup. Do not read I as a correlation bounded to [-1, 1], an effect size with universal scale, a map of where clusters occur, or proof of a mechanism. The null expectation often is approximately `-1/(n-1)` under randomization, not exactly zero. Significance is not magnitude.

**Global Geary's C** weights squared differences and is more local-sensitive than Moran's I; lower-than-null C suggests positive similarity, higher suggests negative association (usual interpretation). Consider it as a complement when local contrasts matter. For binary categories use join-count statistics rather than pretending category codes are continuous. Use Getis-Ord G for a question specifically about concentration of high/low values, not as a renamed Moran. Local Getis-Ord Gi* addresses local high/low hotspots; it does not classify high-high/low-low and spatial outliers as local Moran does. Use local Geary when local dissimilarity is the target.

For global inference choose the null and test direction deliberately:
- Analytical normal/randomization results depend on distributional assumptions and weight structure. They are not synonymous. Inspect the specific result field/documentation for the installed `esda` release.
- Permutation inference commonly shuffles observed attribute values over fixed locations/weights (a randomization null), producing a reference distribution and pseudo-p. This tests exchangeability under that null; it does not repair confounding, spatial trend, sampling bias, or an inappropriate W. Specify one-/two-sided alternative and permutation count; set seed where API supports it. Finite permutations limit p-value resolution; do not claim finer precision than simulated resolution. More permutations improve Monte Carlo resolution, not model validity.
- Report statistic, null expectation/reference, inference type, p-value and sidedness, permutations/seed, W construction/transformation, sample size and interpretation. Avoid a p-value-only conclusion.

### 4. Local analysis and multiplicity

Local Moran's I (LISA) measures each unit's association with its weighted neighboring values. Under conventional centered/scaled value and lag quadrants: **high-high (HH)** and **low-low (LL)** indicate like-valued local association; **high-low (HL)** and **low-high (LH)** are potential spatial outliers. A quadrant category alone is descriptive, not inferential: call it a statistically supported local pattern only after a declared local test and significance handling. Confirm quadrant coding (e.g., `geoda_quads`) and software convention, especially before comparing packages.

Local tests multiply the number of opportunities for false discoveries and are dependent. Choose and report a multiplicity strategy appropriate to exploratory vs confirmatory goals (e.g., unadjusted p-values explicitly exploratory, or an adjustment such as Bonferroni / Benjamini-Hochberg with its assumptions/interpretation). Show raw and adjusted threshold/measure where useful. Do not label an unadjusted map-wide set as definitive discoveries. Inspect local results against observed values and neighbors; map significant HH, LL, HL, LH separately and distinguish nonsignificant units. A Local Moran significance map is not itself a hotspot map. State that local inference is conditional on the chosen W and local permutation scheme.

## Implementation pattern (adapt after inspecting installed APIs)

```python
import numpy as np
import geopandas as gpd
import libpysal
from esda import Moran, Moran_Local

# Stable ID is essential; use the identical subset/order for W and y.
gdf = gpd.read_file("input.gpkg")
id_col, value_col = "unit_id", "value"
assert gdf[id_col].notna().all() and gdf[id_col].is_unique
assert gdf[value_col].notna().all()
# For distance-based weights, reproject first to a suitable projected CRS.
# For polygon contiguity:
w = libpysal.weights.Queen.from_dataframe(gdf, ids=id_col)
print(w.n, w.islands, w.cardinalities)
# Resolve/report islands intentionally before proceeding; never ignore silently.
assert list(w.id_order) == list(gdf[id_col])  # if not, explicitly reorder data
# Explicit alignment robust to any chosen id_order:
y = (gdf.set_index(id_col).loc[list(w.id_order), value_col]
     .to_numpy(dtype=float))
assert len(y) == w.n and np.isfinite(y).all()
w.transform = "r"  # deliberate choice; compare justified alternatives
mi = Moran(y, w, transformation="r", permutations=999)
print(mi.I, mi.EI, mi.p_sim)  # confirm field semantics in installed esda docs
lm = Moran_Local(y, w, transformation="r", permutations=999, seed=12345)
# Confirm API supports seed; result fields and quadrant convention vary by version.
local_stat, local_p, quadrant = lm.Is, lm.p_sim, lm.q
```

The snippet is a pattern, not a universal turnkey script: API signatures and result attributes vary across releases; the example presumes valid areal units and no islands after explicit handling. Inspect `help(Moran)`, `help(Moran_Local)`, package versions, and official docs for the installed version. If weights were built from GeoDataFrame with a different index/ID convention, check `id_order` explicitly. Avoid relying on row order by accident. For Local Moran, `p_sim` semantics/sidedness can be unusual/version-sensitive; check documentation (current esda describes a particular one-sided extremeness alternative), and do not automatically double every local p-value. Distinguish `p_sim`, normal-approximation fields, and randomization/analytical fields. Seed behavior can differ with parallel execution; verify reproducibility empirically.

For a lightweight array/ID preflight, the package's `alignment_checks.py` has `validate_alignment(ids, weights_ids, values)`. It flags duplicate IDs, mismatched membership/order, value-length mismatch, and non-finite values; it does **not** validate geometry, CRS, neighbor graph, or statistical inference. Use it before constructing the `y` array and still perform the GIS-specific checks above.

### Geographic falsification of cluster interpretation

Inspect a near pair disconnected by a river or mountain, an island or study-edge unit, a small-population extreme rate and a region with large-scale covariate trend when relevant. Compare whether changing to a defensible alternative interaction model alters clusters, outliers or global association. Verify local significance against multiplicity and source reliability; an HH/LL quadrant is descriptive until supported by inference and is never causal proof. Report whether results are robust to neighborhood concept and the modifiable areal unit rather than selecting weights that maximize the statistic.

## Verification, expected outcomes, and errors

Before interpreting output, verify:

1. **Data/graph:** counts agree; no unintended exclusions; IDs unique and matching; CRS units meaningful; geometry and W construction reasonable; islands/components understood; row-standardization done as intended; no all-zero or constant y. Constant y makes association undefined/uninformative.
2. **Numerical sanity:** recompute global I independently for a small hand-built graph or compare with an independent implementation under identical W, scaling and transformation. Check permutation output has expected size/range, deterministic results with fixed seed if promised, and p-value resolution compatible with permutation count. A very small p cannot compensate for a misaligned y/W.
3. **Synthetic counterexamples:** a deliberately smooth gradient/cluster should usually produce positive association under a compatible W; alternating checkerboard-like values can produce negative association; random values should not be asserted to be significant in every run. Use repeated seeds or exact expectations, not one lucky realization. These are diagnostic behavior checks, not proof for the real dataset.
4. **Local map:** join outputs by stable IDs, not position; verify no duplicate/missing joins. Reconstruct quadrant logic against centered y and spatial lag, confirm local signs and labels, and inspect cluster members and neighbors. Map significant HH, LL, HL, LH separately and nonsignificant units distinctly. Render and inspect map scale/legend, boundaries and missing data.
5. **Robustness and interpretation:** compare justified W/normalization and relevant variable preparation; describe stability. Report spatial support, variable, W definition/parameters, transformation, statistic, null and inference, permutations/seed, multiplicity policy, effect/statistic and limitations. State what the test supports and what remains untested.

Common failures: computing planar distances in longitude/latitude; allowing GeoPandas row order to diverge from weights ID order; using an arbitrary distance threshold; silently dropping disconnected units; misreading Rook/Queen topology; confusing row-standardized lags with counts; treating I as bounded correlation or p as probability the null is true; confusing two-tailed analytical p-values with a one-sided permutation p-value; calling every local category a significant cluster; ignoring multiple testing; mapping local output by row index; and attributing causal meaning. Stop short of strong claims when context or inference is inadequate; report descriptive results with the unresolved assumption made explicit.

## Evidence and limits checked

Official PySAL/esda and libpysal documentation and upstream `esda` code were inspected for the documented API semantics cited by the build references. Current online docs may differ from the installed version; verify locally. No particular dataset, CRS, data schema, installed package, or independent evaluation cases were supplied. The helper is a narrow consistency aid, not a validated GIS or statistical pipeline.

## Decision rules and supporting evidence

### choose-and-audit-weights

When: When defining or interpreting spatial autocorrelation, before computing any statistic or changing neighborhood structure.

Action: First articulate the real geographic interaction and observation process—shared border, physical or transportation connection, diffusion distance, population mixing or another mechanism—together with scale, barriers, spatial units and time. Choose contiguity, KNN or distance weights only as an explicit model of that process; reject mechanically convenient neighbors that contradict known geography, then set stable IDs; inspect ID order, neighbor counts, islands/components and geometry/CRS; document transformations and check plausible alternatives.

Limits: No universal weights or threshold is correct. Do not silently connect islands or assume row standardization is automatically best. API defaults around GeoDataFrame index/IDs can change, so explicitly set and verify IDs.

Check: Assert n and unique IDs align; inspect graph cardinalities/islands/components and map edges; verify intended symmetry/directedness and row sums after transformation; report sensitivity to plausible weight choices.

Sources: [https://pysal.org/libpysal/stable/user-guide/weights/weights.html](https://pysal.org/libpysal/stable/user-guide/weights/weights.html), [libpysal](https://pysal.org/libpysal/dev/generated/libpysal.weights.DistanceBand.html)

### select-global-test-and-inference

When: When asked whether a numeric variable exhibits overall spatial association, before drawing a global conclusion.

Action: Use global Moran's I for broad linear similarity/dissimilarity across a justified W; consider Geary's C when local squared differences are important, and choose a null and sidedness deliberately. Report statistic, expected/reference value, inference type, p, W and permutation settings.

Limits: Moran's I is not bounded as a correlation and significance does not measure magnitude or causality. Analytical and permutation p-values are not interchangeable; permutation inference tests a specified randomization null, not model validity. Verify result field semantics against installed esda version.

Check: Check y/W alignment, compare I to its documented null expectation, state analytical vs permutation procedure and sidedness, seed/permutations; independently recompute a small example or compare with a matching implementation.

Sources: [https://pysal.org/esda/stable/generated/esda.Moran.html](https://pysal.org/esda/stable/generated/esda.Moran.html), [esda/esda/moran.py at main · pysal/esda](https://github.com/pysal/esda/blob/main/esda/moran.py)

### local-inference-and-multiplicity

When: When identifying where local clusters or spatial outliers occur after global or substantive motivation.

Action: Use Local Moran/LISA for local like-value association and potential spatial outliers; interpret HH/LL/HL/LH jointly with centered value and spatial lag; distinguish descriptive quadrants from statistically supported local evidence, and address multiple comparisons.

Limits: Do not treat unadjusted local p-value maps as confirmatory. Local statistic p_sim uses a specific permutation alternative and may be one-sided; verify the installed version's fields and quadrant convention. Getis-Ord targets high/low hotspots, not the same local Moran categories.

Check: Check local statistic, p field, quadrant encoding and reference null; apply/report a prespecified multiplicity policy; inspect clusters/outliers and neighbors; verify join by stable IDs and visualize.

Sources: [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html), [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html), [https://pysal.org/esda/stable/user-guide/local.html](https://pysal.org/esda/stable/user-guide/local.html)

### validate-analysis-units

When: Before analysis and again before interpreting output, especially when rows have been filtered, reordered, normalized, or mapped.

Action: Audit finite values, unique stable IDs, valid geometry and CRS units, observation support, denominators for rates, and alignment of y with W IDs; inspect distribution/map and clearly state preprocessing and support.

Limits: There is no universal transformation, rate adjustment, aggregation scale, or missing-value policy. Descriptive results may be useful with incomplete metadata, but state assumptions and withhold unsupported inferential claims. Permutation inference does not cure data defects.

Check: Confirm analyzed row count equals W.n; assert unique IDs, finite y and exact id_order alignment; verify CRS and geometry visually/structurally; inspect missingness, outliers and rate denominators; test the output join by ID.

Sources: [https://pysal.org/esda/stable/user-guide/global_morans_i.html](https://pysal.org/esda/stable/user-guide/global_morans_i.html)

### implement-reproducibly

When: When translating the analysis plan into Python or handing code/results to another analyst.

Action: Check installed libpysal/esda versions and local API docs; create weights with explicit IDs, align y by id_order, set transformation/permutation count/seed explicitly where supported, and retain the analysis settings with results.

Limits: Do not copy result attribute names or random-seed behavior across versions without checking. The guide's code is illustrative; exact API compatibility and islands handling depend on installed packages/data.

Check: Run a small known example, assert row/ID alignment and expected result dimensions, rerun with fixed seed to check reproducibility, and compare a hand-computed or independently implemented statistic with matching weights and normalization.

Sources: [esda](https://pysal.org/esda/stable/generated/esda.Moran_Local.html), [esda/esda/moran.py at main · pysal/esda](https://github.com/pysal/esda/blob/main/esda/moran.py)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- The executable helper only checks ID uniqueness/order/membership and finite-value alignment; it does not validate GIS geometry, CRS, weights construction, statistical inference, or map correctness.
- Six builder-authored helper cases passed; no independently supplied reference suite or user dataset was available, so the GIS/statistical guidance has not been independently benchmarked.
- PySAL APIs and inferential field semantics change by version; future agents must verify against their installed documentation and test actual data.
