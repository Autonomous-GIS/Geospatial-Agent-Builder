# Python GIS multi-indicator spatial screening

## Purpose and boundaries

Use this skill to design transparent, reproducible spatial screens that compare locations or areas on multiple indicators. “Screening” prioritizes attention or identifies relative patterns; it does not establish causality, legal compliance, engineering feasibility, or a final siting decision. It applies to raster cells, parcels, grid cells, neighborhoods, or other declared alternatives. Do not silently select indicators, weights, cutoffs, preferred direction, or policy objectives when they are unspecified: ask, or present clearly labeled scenarios and assumptions.

A multi-criteria evaluation (MCE) has alternatives, criteria/indicators, and a combination rule. Separate **factors** (graded preferences) from **constraints** (hard exclusion/eligibility). Weighted linear combination (WLC) is a transparent additive model, but not the only method; choose a rule to match actual decision logic. Geo-spatial support, temporal reference, and scale are part of the model, not mere file-preparation details. [UCGIS GIS&T BoK, Rinner & Jankowski (2024)]

## Geographic decision structure before the score

**Multi-indicator screening is a scientific and normative model of a place-based decision, not merely weighted arithmetic.** Begin with the actual goal: which places could serve which people or processes, what geographic relationships enable or prohibit the proposed action, and what "better" means under explicit stakeholder priorities.

1. **Define the alternatives and geography:** A parcel, raster pixel, settlement, catchment or district embodies different spatial support. Decide whether choices are sites, routes, regions or populations, and whether boundaries reflect true constraints or merely reporting.
2. **Separate causal or physically meaningful indicators from conveniences:** Distance to a road is not the same as accessible transport; a slope average may hide impassable subareas; a hazard surface is not equivalent to measured personal risk. Select indicators only when their mechanism or operational role in the decision is explained.
3. **Specify non-compensable geography:** Legal exclusion, flood risk, protected habitat, access barriers or unsuitable terrain may be hard constraints if the domain makes them non-negotiable. Weighted sums should not allow proximity to compensate for a physically impossible or legally prohibited site.
4. **Choose scale and transfer rules:** Input layers must be comparable at the decision unit and time. Interpolation, rasterization, crosswalks and buffering can change what the indicators mean; do not silently equate cells with property owners or areal averages with local conditions.
5. **Choose tradeoff structure and parameters from the decision:** Standardization, weights, thresholds and compensation need stakeholder or evidence-based rationale. Do not pick weights to make preselected sites rank high.
6. **Test spatial robustness:** Inspect geographic clusters of excluded/selected places, edge effects, poorly observed zones and changes under plausible criteria/weight/support choices; explain which choices drive the result.

**Decision contract:** alternatives, intended decision and affected population/process; source semantics and spatial support; hard constraints, permissible tradeoffs, parameters and their justification; uncertainties and scenarios. The ranking is a screen to investigate, not proof that one location is optimal in the real world.

## Decision workflow

### 1. Define alternatives, objective, and decision logic

First establish the real geographic decision, affected people/processes, physically or legally feasible alternatives and spatial relationships. Decide whether a high score represents suitability, accessibility, exposure, need or priority and what evidence supports that interpretation. Then document user, study boundary, time, decision units, and whether results are rankings, threshold screens or eligibility maps. For each indicator capture source/version/date, units, spatial/temporal coverage, quality, intended meaning, and benefit/cost direction. Distinguish continuous factors from categorical indicators and hard constraints. A threshold that represents a policy/legal rule needs a task-specific authoritative source; do not infer one from the data distribution.

Choose a simple method by decision semantics:

- **Boolean constraints / masking**: use for genuine non-negotiable exclusions; keep the constraint map separate and preserve the reason an alternative is excluded. A high factor score must not compensate for a violated constraint.
- **WLC / weighted sum**: use where tradeoffs are genuinely compensatory and indicator scores are meaningful on a common preference scale. For alternative `i`, `S_i = sum_j(w_j * x_ij)`, with nonnegative weights summing to one and oriented comparable scores. This permits a low criterion score to be offset by high scores elsewhere.
- **Threshold/rule-based screen**: use when the decision specifies minimum conditions or combinations of conditions rather than trade-offs. Show each rule and its pass/fail result.
- **OWA, AHP, outranking, ideal-point, or other MCDA**: only when the decision needs their distinct preference/risk semantics and the agent can explain and validate them. AHP elicits relative weights through pairwise comparisons; it does not make subjective judgments objective. Avoid increasing method complexity without an actual decision need.

Check whether indicators are redundant or correlated before summing: correlated proxies can implicitly double-count a construct. Do not mechanically delete correlated measures; explain the conceptual decision and compare scenarios. Keep criterion values/contributions visible alongside any composite.

### 2. Choose and harmonize spatial support

The support is the unit to which every indicator refers. Decide it from the phenomenon, decision alternatives, source resolution, and appropriate measurement scale; do not assume finer output pixels create finer evidence. For polygons, use a stable unique key and explicit aggregation (e.g. area-weighted mean, population-weighted mean, sum, rate recomputed from numerator/denominator, maximum, or fraction meeting a threshold) that matches indicator meaning. For rasters, set one target CRS, affine transform, extent, width/height, and pixel alignment; reproject/resample each source onto that exact grid. Rasterio’s `reproject` maps destination pixels, defined by CRS and transform, to source pixels; set those parameters explicitly.

Use a suitable projected CRS for distance/area calculations; geographic longitude/latitude units are angular. In GeoPandas, `to_crs()` transforms coordinates; `set_crs()` only assigns CRS metadata and must not be used to disguise coordinates. Check the CRS is known, appropriate for location/measurement, and consistent before joins, overlays, area, or distance. A spatial join can duplicate alternatives when several features match; aggregate explicitly and verify row counts. Repair/flag invalid geometries deliberately rather than silently changing boundary meaning.

For raster resampling, choose according to data semantics: nearest neighbor for classes/labels and often counts; continuous interpolation such as bilinear for smoothly varying measurements; area/statistical aggregation when downscaling and preserving totals or distributions matters. Resampling is not neutral. Do not apply bilinear interpolation to category codes or claim it conserves a total. Preserve source nodata masks separately from valid numeric values; never let a nodata sentinel (often zero) enter a mean or score as an ordinary observation. Do not fill missing areas without a justified method and a reported imputation flag.

### 3. Orient, transform, and scale indicators

Convert each factor to an interpretable, common preference scale **before** weighting. State both the formula and why its bounds/curve represent preference, not just convenience. For monotonic min–max scaling over explicitly chosen bounds `a,b` (`a < b`): benefit `x'=(x-a)/(b-a)`; cost `x'=(b-x)/(b-a)`. Clip to `[0,1]` only if the decision intentionally treats values outside the bounds as equivalent to the endpoints; otherwise flag out-of-range values. Define bounds from meaningful thresholds/reference ranges when possible. Sample min/max scaling makes a score dependent on the alternatives included and is highly sensitive to outliers; robust quantiles also change interpretation and should be documented. A nonlinear desirability function is often better for threshold, saturation, or distance-decay preferences.

Test direction with known low/high examples. Invert a measure only if high values truly represent lower preference. For categorical data, explicitly map category to preference/eligibility; category codes are not an ordered scale by default. For constant indicators, min-max denominator is zero: mark non-discriminating or apply a justified fixed preference, never divide by zero. Retain raw values and transformed values for audit.

### 4. Aggregate transparently

For WLC, use only eligible alternatives and complete, valid indicator scores unless the task defines another missingness rule. Normalize explicitly supplied nonnegative weights or reject if their meaning is ambiguous; record raw and normalized weights and verify they sum to one after normalization. Compute `S = Σ w_j x'_j`; retain per-indicator contributions `w_j x'_j`. Do not automatically renormalize weights across whichever indicators happen to be present per location: that makes different places use different models and can inflate partial-coverage scores. If missing indicators occur, default to a missing/indeterminate composite for that alternative; offer explicit imputation or a common available-indicator model only with domain justification, coverage flags, and sensitivity analysis.

Keep exclusions separate from a zero score: zero may mean lowest preference, while ineligible means not evaluated/allowed. Use `NaN`/masked output or a separate eligibility field rather than conflating nodata, excluded, and low. If using thresholds, preserve each component rule and the final rule. Score interpretation is relative to the model, bounds, alternatives, time, and scale; do not call it probability or absolute suitability unless it has been calibrated for that meaning.

### 5. Quantify robustness and communicate limitations

Run a small, decision-relevant scenario set varying plausible weights, scaling bounds/curves, thresholds, and (where relevant) support/resolution. Compare score distributions, rank changes, top-priority overlap, and eligibility changes; flag locations whose status is unstable. Where input uncertainty is quantified, propagate it; otherwise label scenario analysis as sensitivity, not a probability distribution. Report indicator coverage, missingness and exclusions, data dates, transformations, resampling/aggregation, weights, constraint logic, assumptions, and limitations. Spatial autocorrelation and the modifiable areal unit problem mean a map at one support may not answer a question at another; show alternative scales when scale sensitivity matters.

Expected outputs typically include an auditable table or raster with stable location identifiers, raw and transformed indicators, eligibility/exclusion reasons, composite score, optional rank/class, data-coverage flags, and metadata; plus maps of components and composite. Avoid arbitrary quantile classes as if they were decision thresholds. Maps should distinguish missing and excluded from low scores and include units, CRS, dates, legend, and a readable explanation. If a class is needed, disclose the classification method and thresholds.

## Python implementation pattern

Use `geopandas` for vectors, `rasterio` for raster IO/warping/masks, `numpy`/`pandas` for numeric tables, and `shapely` for geometry operations. Pin/report versions for reproducible production. Make alignment explicit before arithmetic: Pandas operations align labels; NumPy array operations do not know spatial identity. For vector data, merge indicators by stable ID and assert one row per alternative. For raster data, assert identical shape, transform, CRS, and valid-data masks before cellwise combination.

A minimal WLC can be implemented with NumPy after preparing one score array per indicator and one common validity mask:

```python
# x: dict[str, np.ndarray] of oriented scores; masks: dict[str, np.ndarray] of valid-data masks
# eligible: bool array produced by explicit hard constraints
assert all(a.shape == template.shape for a in x.values())
assert all(np.isfinite(a[masks[k]]).all() for k, a in x.items())
valid = eligible.copy()
for k in x:
    valid &= masks[k]
score = np.full(template.shape, np.nan, dtype="float32")
score[valid] = sum(weights[k] * x[k][valid] for k in x)
```

This is a sketch, not a complete raster pipeline: also validate identical grid metadata, weight keys/nonnegativity/sum, score ranges, nodata encoding on write, and output metadata. Select resampling, transform, extent, and nodata handling per input. For polygon indicators, calculate statistics using the intended area/weighting denominator, not an unweighted average of fragments unless that is correct. Use context managers for datasets and reopen outputs after writing.

A tested, dependency-free scoring helper is included in [`helpers/scoring.py`](helpers/scoring.py). It implements explicit-bound min–max orientation and strict complete-case WLC; it does not decide GIS alignment, choose policy parameters, impute missing values, or represent raster masks/constraints beyond a supplied eligibility flag.

### Geographic validity of screening outcomes

Test at least one high-scoring but physically infeasible alternative, one suitable-looking site with poor data coverage, and one border/scale-sensitive alternative when relevant. Verify that hard exclusions cannot be compensated by high factor scores, that travel or environmental measures correspond to the real geographic process, and that missingness does not become an artificially low cost. Compare the top selections under defensible weights, thresholds and analysis-unit scales; report changed rankings with their underlying geographic mechanisms, not just sensitivity percentages. A mathematically reproducible score does not independently validate the policy objective or geographic suitability.

## Verification checklist: test the decision, not only the code

- **Input/provenance:** confirm sources, dates, units, temporal consistency, CRS, geometry validity, unique IDs, and expected extent; compare source metadata with task assumptions.
- **Spatial alignment:** inspect bounds/footprints; assert vector CRS before operations; for rasters compare CRS, transform, shape, resolution and nodata masks; sample known locations or a tiny hand-built grid. Confirm resampling behavior on categorical and continuous examples.
- **Indicator semantics:** hand-calculate several transformed values including bounds, reversed/cost direction, missing, out-of-range and constant inputs; inspect histograms/quantiles and maps for reversed signs, clipping, or artifacts.
- **Aggregation:** independently calculate one or more alternatives by hand; assert weights and key correspondence; check ineligible alternatives remain excluded, missing values do not become zero, scores are finite/in-range, and contributions sum to the composite within floating tolerance.
- **Plausibility/robustness:** map components, eligibility, missingness, and composite; investigate surprising hotspots and edge effects. Compare policy-plausible parameter scenarios and support choices; report where rankings/classes change substantially.
- **Output:** reopen generated files; verify feature/cell counts, ID uniqueness, CRS/transform, nodata and field types; confirm a known value survived export. Save parameters, source versions, code/version, and scenario definitions with outputs.

Do not report “validated” merely because code ran or a map looks plausible. State which checks were performed and what remains unverified.

## Decision rules and supporting evidence

### support_crs_alignment

When: Before calculating distances/areas, spatial joins, overlays, raster cellwise combinations, or polygon-to-raster summaries.

Action: Determine which geographic features or populations are the true alternatives and what process scale makes indicators comparable. Choose a meaningful support before performing alignment, preserving categorical/physical semantics and source quality; then transform vector CRS and define the target raster CRS, transform, extent and shape. Choose aggregation/resampling based on measurement semantics and check masks/alignment.

Limits: Reprojection or resampling does not resolve an inappropriate scale or justify a particular support. The referenced Rasterio page documents warp mechanics, not a universal best resolution or resampling rule.

Check: Assert known CRS and consistent raster grid metadata; verify vector IDs/cardinality; test known locations/polygons and nodata on a small fixture; review support and aggregation against the phenomenon.

Sources: [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [UCGIS GIS&T BoK | [AM-03-013] Multi-Criteria Evaluation](https://gistbok-ltb.ucgis.org/current/print/concept/AM-03-013)

### indicator_transform

When: Before combining criteria whose units, ranges, direction, or categorical meaning differ.

Action: Define a preference mapping per criterion, orient so higher values mean more preferred when appropriate, select meaningful scaling bounds/curve, preserve raw values, and test direction and boundary cases.

Limits: No standardization formula is universally correct; min-max scaling depends on chosen bounds and can be sensitive to outliers and alternatives. Do not treat encoded categories as ordered without justification.

Check: Hand-calculate both ends and an interior case for every mapping; test cost/benefit orientation, missing/out-of-range/constant cases; inspect raw and transformed distributions and component maps.

Sources: [UCGIS GIS&T BoK | [AM-03-013] Multi-Criteria Evaluation](https://gistbok-ltb.ucgis.org/current/print/concept/AM-03-013), [UCGIS GIS&T BoK | [AM-03-013] Multi-Criteria Evaluation](https://gistbok-ltb.ucgis.org/current/print/concept/AM-03-013)

### aggregation_semantics

When: When selecting how criteria combine and deciding whether a low score can be offset by other criteria.

Action: Use hard constraints for true exclusion conditions and WLC only where compensation reflects the decision; disclose weights, retain component contributions, and compare alternatives if tradeoffs are uncertain.

Limits: Weights and factor scores embody value judgments. WLC is not universally appropriate; double counting correlated/redundant factors can inflate importance. Do not infer policy priorities from numeric data alone.

Check: Check hard exclusions cannot be compensated; hand-compute examples; assert weights are nonnegative and sum to one; inspect weighted contributions; test plausible alternate weights and compare ranking stability.

Sources: [UCGIS GIS&T BoK | [AM-03-013] Multi-Criteria Evaluation](https://gistbok-ltb.ucgis.org/current/print/concept/AM-03-013), [UCGIS GIS&T BoK | [AM-03-013] Multi-Criteria Evaluation](https://gistbok-ltb.ucgis.org/current/print/concept/AM-03-013)

### robustness

When: When weights, indicator scores, data coverage, scaling choices, or analysis scale are uncertain or partly judgment-based.

Action: Report missingness and input limits; compare plausible scenarios for weights, scaling, thresholds and support; identify locations whose score/rank/class or eligibility is unstable. Separate sensitivity scenarios from probabilistic uncertainty propagation.

Limits: Scenario analysis cannot assign probabilities to outcomes unless inputs and distributions are justified. Missing data does not itself justify automatic imputation or dropping all descriptive analysis.

Check: Run explicitly documented parameter scenarios; compare rankings/top-area overlap and map changes; disclose coverage and assumptions; avoid reporting sensitivity frequencies as probabilities absent a probability model.

Sources: [UCGIS GIS&T BoK | [AM-03-013] Multi-Criteria Evaluation](https://gistbok-ltb.ucgis.org/current/print/concept/AM-03-013), [UCGIS GIS&T BoK | [AM-03-013] Multi-Criteria Evaluation](https://gistbok-ltb.ucgis.org/current/print/concept/AM-03-013)

### implementation_checks

When: When building or delivering a Python pipeline that joins indicators, warps rasters, scores alternatives, or writes GIS outputs.

Action: Use explicit CRS/grid identity and stable alternative keys; track valid-data masks and constraints independently; include assertions and hand-calculated fixtures; reopen outputs and inspect metadata and known results.

Limits: A successful script, visual plausibility, or exact grid shape alone does not establish analytical correctness. Verify transformation/aggregation meaning, output nodata semantics, and package-version-specific APIs.

Check: Test using a tiny synthetic fixture with known alignment and hand scores, including nodata and exclusions; assert dimensions, keys, weight sum, finite range and output metadata; reopen output and compare expected values.

Sources: [Reprojection — rasterio 1.4.4 documentation](https://rasterio.readthedocs.io/en/stable/topics/reproject.html), [Projections — GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Executable checks are builder-authored hand-calculated cases for the GIS-agnostic scaling/WLC helper only; they do not independently validate end-to-end GIS workflows or the broader conceptual guidance.
- No independently supplied reference suite or external expert review was available, so semantic correctness and improvement over a baseline remain unestablished.
- CRS selection, geometry behavior, raster alignment/resampling, polygon aggregation, and file export are guidance patterns rather than a tested production pipeline; verify APIs against the installed package versions and task data.
- Weights, criteria, scaling bounds, thresholds, support, and policy interpretations remain task-specific and must not be inferred by the skill.
