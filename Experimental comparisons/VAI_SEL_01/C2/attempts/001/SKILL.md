# Python GIS for healthcare accessibility indicators

## Purpose and scope

Use this skill to help plan, calculate, interpret, and validate **spatial healthcare accessibility** indicators with Python GIS. The objective is to answer a specific planning or equity question, not to produce a particular model by default. No jurisdiction, service type, target group, source schema, travel mode, or software versions are assumed. Common tools include pandas/GeoPandas, Shapely/pyproj, rasterio, networkx/OSMnx, and external routing or travel-time matrices; verify current APIs locally.

A geographic-access model estimates potential spatial opportunity. It does not on its own measure affordability, quality, appointment availability, cultural acceptability, realized utilization, or health outcomes. Access is multidimensional and has no single agreed definition [McGrail 2012](https://doi.org/10.1186/1476-072x-11-50). Keep that distinction visible in names, maps, and conclusions.

## GIScience-first method selection: choose a theory of accessibility

**Spatial accessibility is a relationship between people, services and geographically constrained movement—not a distance function or a fixed GIS recipe.** Select the indicator only after stating the service process, whose access matters, and what the available data can justify. Treat advanced optimization as an implementation option, not a substitute for a defensible accessibility construct.

Reason in this order:

1. **Whose opportunity is being evaluated?** Define relevant people or subgroups and their spatial distribution, needs, time context and plausible modes. A census-area centroid may be a poor stand-in for where its population lives, especially with large rural areas, water or uninhabited terrain.
2. **What service counts?** Specify facility eligibility, actual service offered, supply units/capacity and availability. A hospital point does not automatically imply staffed capacity, eligibility, open appointments or suitability for the studied group.
3. **What is geographic impedance?** Decide whether meaningful proximity follows Euclidean distance, geodesic distance, road travel time, public transport schedules, walking accessibility or another barrier/behavior model. Rivers, mountains, disconnected networks, traffic, hours and border crossings can make straight-line proximity misleading.
4. **What interactions matter?** If closest facility alone answers the question, choose nearest travel cost. If supply volume and competing demand matter, prefer a documented catchment, 2SFCA/E2SFCA or gravity construct. If cross-boundary flows, variable catchments or decay are plausible, examine them deliberately rather than imposing administrative containers.
5. **What variation is geographically important?** Consider urban/rural density, service specialization, boundary/edge truncation, aggregation (MAUP), subgroup mobility and season/time. Make the threshold/decay/weights a substantive assumption with alternatives, not an arbitrary numerical hyperparameter.
6. **What can the indicator establish?** A map of potential modeled access is not realized service use, personal eligibility, healthcare quality or a causal health effect. Declare missing factors, coverage, uncertainty and the population/geographic support of conclusions.

**Method-selection record:** geographic planning question, demand and supply constructs, impedance mechanism, cross-boundary assumptions, proposed method versus simpler alternatives, parameter rationale, geographic sensitivity tests and limits. Reassess these choices when validation reveals a mismatched process.

## Start with the question and data

Before coding, identify:

- **Service and capacity:** what counts as a relevant facility/service (primary care, emergency, specialty, etc.)? Are capacity data clinician FTE, visits, beds, or just facility presence? Is capacity comparable across sites and dates?
- **Population and need:** where are potential users located and what denominator is relevant? Total residents may be a poor proxy for service-specific need; define subgroups when warranted.
- **Travel behavior:** origin representation (census centroid, population-weighted point, grid cell), destination (facility entrance/site), mode, time period, and impedance (time, network distance, or straight-line distance).
- **Decision and scale:** proximity screening, potential supply relative to demand, service-area comparison, or equity analysis? At what geography and for whom?
- **Data quality and scope:** source dates, geocoding quality, duplicate/inactive sites, suppressed/missing population, network coverage, cross-boundary destinations, and licensing/privacy conditions.

Missing inputs need not end all analysis. Without reliable capacity or demand, report a clearly labeled proximity or facility-count description; do not call it capacity-adjusted access. Without validated routing, describe straight-line proximity as such. If geographic coordinates or population distributions are too coarse, explain which descriptive result remains defensible and avoid stronger claims.

### Decide by geographic mechanism, not formula complexity

Ask which assumptions a geographical explanation requires. Nearest-distance measures ignore capacity and competing demand but may be adequate for basic proximity. Container-based provider ratios assume the region is a relevant service market and can mask access across its edges. Two-step floating catchment measures model overlapping provider markets and population competition but depend strongly on chosen catchments and travel mode. Enhanced decay and variable-catchment variants can be more geographically plausible when evidence supports distance sensitivity or urban–rural heterogeneity; they are not automatically more accurate everywhere.

Before recommending a measure, sketch one geographic counterexample where it could fail: a river with one distant crossing, a sparsely populated rural region, a dense urban corridor with over-subscribed services, a boundary hospital used by neighboring areas, or a coarse centroid far from residents. The candidate indicator must either handle that mechanism or state its limitation.

## Choose the indicator by construct

- **Nearest facility distance/time:** use when the question is simply how near the closest qualifying service is. Return the nearest value and, where useful, the facility ID; this does not account for competing demand or capacity.
- **Provider-per-population ratio (PPR):** use for a defined administrative unit only when local denominators and supply are meaningful and cross-boundary access is limited or deliberately ignored. State numerator, denominator, date, and scaling (e.g., clinicians per 10,000 people). Boundary effects and within-area differences can dominate.
- **2-step floating catchment area (2SFCA):** use when overlapping provider/population catchments and competition for service supply matter. For a provider j, calculate `R_j = S_j / Σ_i(P_i w_ij)` over origins i in its catchment. Then for each origin i calculate `A_i = Σ_j(R_j w_ij)` over providers in its catchment. Conventional 2SFCA uses a binary weight (1 inside a maximum travel threshold, 0 outside), treating in-catchment locations equally and outside locations as inaccessible. The score is potential capacity per demand under those assumptions, not actual flows.
- **Enhanced 2SFCA / gravity variants:** use a continuous or zonal distance-decay weight when nearer opportunities should contribute more, or variable catchments when a single cutoff poorly represents heterogeneous markets. These choices change results and should be justified and sensitivity-tested. McGrail’s Victoria comparison found that decay functions alone could be problematic, especially in metropolitan settings, and examined their combination with variable catchments; this is context-specific evidence, not a universal prescription. A gravity/accessibility model without a hard catchment may suit a broader opportunity-decay question, but still needs explicit decay, capacity, and demand assumptions.
- **Multimodal or subgroup models:** use only when mode-specific networks/data and defensible population group information are available. Do not imply that a multimodal average reflects every resident’s travel behavior.

Report the equation/variant in words or symbols, units of its inputs and output, catchment/decay, and what population/service the score represents. If rankings or investment choices change under reasonable methods, show that sensitivity rather than choosing the desired result.

## Python workflow

1. **Inspect and normalize inputs.** Read tables with stable unique IDs. Validate facility type/status, supply values/units, population counts, geocoding, duplicates, missingness, dates, and boundary coverage. Keep distinct states for true zero, unknown, suppressed, unreachable, and outside study area.
2. **Check spatial reference and geometry.** Confirm each layer's CRS; transform with `to_crs`, never merely relabel coordinates with `set_crs`. GeoPandas documents CRS as the interpretation of coordinates; use an appropriate projected CRS for planar distance/area calculations, and use geodesic tools where appropriate. Check coordinate ranges, empty/invalid geometries, and align points to the intended origins/destinations. Use a representative point or population-weighted location when a polygon centroid is outside the inhabited area; neither resolves within-zone variation.
3. **Build travel impedance.** For travel time, use a documented mode-specific routing network/service or validated OD matrix; check one-way streets, barriers, ferries, speed assumptions, access legs, departure-time assumptions, and coverage. For distance, use network or correctly projected/geodesic measurement. Do not silently replace failed routes with zero or treat uncomputed pairs as unreachable. Buffer the study boundary / include plausible external providers because residents can cross borders.
4. **Compute.** Generate complete/known OD coverage or a documented sparse matrix with explicit unreachable status. Apply a cutoff consistently to both 2SFCA steps. Apply decay weights consistently, if that is the selected variant. Avoid accidental many-to-many joins and duplicate provider/population rows. Use spatial indexes or batched routing for scale, but preserve auditable IDs and semantics.
5. **Summarize and map.** Return indicator values with origin IDs and relevant diagnostics (e.g., nearest time, number of reachable sites, weighted demand, routing coverage, or no-access status). Choose map class breaks and denominators that do not obscure extremes; map missingness separately. Aggregate population-weighted values using an appropriate denominator, not an unweighted mean of area-level rates unless that is the intended statistic.
6. **Reproduce.** Record source/version/date, software versions, CRS, study extent, travel mode/network, capacity/population definitions, catchment/decay, transformations, exclusions, and random seeds if any.

### Small reference helper

`twosfca.py` beside this skill implements weighted 2SFCA from dictionaries and a **complete origin-provider impedance matrix**. `None` means an OD pair was explicitly evaluated but unreachable; omitted pairs raise an error so missing route coverage cannot silently mean zero access. The default is binary catchment weight; an optional callable returns a weight in `[0, 1]`. Example:

```python
from twosfca import weighted_2sfca

result = weighted_2sfca(
    supply={"clinic_1": 10, "clinic_2": 20},  # same capacity unit
    demand={"area_A": 100, "area_B": 100},    # people / need units
    travel={("area_A", "clinic_1"): 0,
            ("area_B", "clinic_1"): 10,
            ("area_A", "clinic_2"): 10,
            ("area_B", "clinic_2"): 0},
    cutoff=10,  # same units as travel; inclusive
)
```

The returned `provider_ratio` values have capacity per population-unit dimensions; `accessibility` sums those ratios at each origin. Choose coherent input units (e.g., FTE and persons, or visits/day and eligible persons); scale/label output for communication. This is a compact reference calculation, not a routing engine, file reader, CRS validator, health-need model, or replacement for production data QA. Test against the target method’s exact convention before adapting it to a variant.

## Common failure modes and checks

- **Degrees treated as meters; CRS mislabeled.** Inspect CRS and axis/units, transform appropriately, and compare a known distance. A plausible-looking map is not a unit check.
- **Euclidean buffer called a travel catchment.** Label straight-line proximity; do not imply road travel time. Inspect selected OD pairs, routing paths, and mode/network coverage.
- **Facility counts substituted for capacity or all residents for need without caveat.** Name the proxy, inspect source completeness and dates, and test alternate defensible measures.
- **Hard threshold, decay, or market boundary treated as natural fact.** Plot/summarize scores under plausible alternatives; note especially rural/urban and edge effects.
- **Cross-boundary providers, duplicates, multi-site organizations, or inactive sites mishandled.** De-duplicate based on the chosen unit (site vs organization), verify status and IDs, and include plausible external options.
- **Missing routes/population silently converted to zero.** Quantify missingness and preserve no-data/unreachable distinctions. Validate source-specific suppression codes before recoding.
- **Centroids and coarse areal units hide local differences; ecological inference.** Use finer population surfaces or representative/population-weighted points when defensible; describe resolution and avoid individual-level claims.
- **Maps imply causal or clinical conclusions.** A modeled spatial score is not utilization, unmet need, quality, or health benefit. Pair it with relevant nonspatial evidence when that is the policy question.

### Geographical plausibility and explanation test

Inspect origin geography, actual facility eligibility/capacity, and reachable networks together with low and high modeled-access locations. For an extreme or surprising area, examine whether the score results from travel barriers, population distribution, capacity, boundary truncation, centroid placement, or a threshold/decay choice. Test at least one plausible alternative if supported by data, and report if rankings or equity contrasts change.

When interpreting inequalities, favor population-aware summaries if the question is about people, but document group definitions and ecological limits. Compare observed service use or independently credible access evidence when available; agreement of formulas alone does not validate the construct. The report must say what part of access was measured and which geographic or social barriers remain unmodeled.

## Verification and expected outcomes

A sound run should produce a documented indicator with known units, stable origin IDs, explicit input/method coverage, and interpretable missing/no-access states—not just a choropleth. Check:

- inputs: unique IDs, expected supply/population totals, valid geometries, plausible coordinates, matching CRS/units, relevant vintages, and no unexplained duplicate/missing records;
- OD: expected pair counts, coverage and failure rates, hand-inspected routes, cutoff-edge cases, and cross-boundary coverage;
- calculation: manually compute a tiny example; confirm both 2SFCA steps, units, and cutoff inclusivity; row-order invariance; nonnegative outputs for nonnegative inputs; zero supply yields zero contribution; doubling supply doubles scores under a fixed network/weighting; missing OD keys fail rather than disappear;
- results: inspect distributions, zero/missing/extreme values, maps, high/low examples, and sensitivity to a plausible threshold/decay/capacity/denominator alternative;
- interpretation: ensure each claim matches the exact indicator, scale, population, and service; disclose unmeasured access dimensions and uncertainty.

A self-authored check suite for the helper was run locally during this build: hand-computable 2SFCA, inclusive cutoff, explicit unreachable pair, zero supply, undefined provider catchment, empty supply/demand, missing OD rejection, invalid input rejection, and supply-scaling invariance passed. These are implementation checks, not independent scientific validation of an indicator, travel source, or local study. The helper depends only on Python standard library and should be retested after edits.

## Geographic method-selection acceptance criteria

Choose an accessibility measure by the geographic mechanism it represents. Define whose access is evaluated, where residents are located, which facilities and capacity count, how travel actually occurs, and whether users compete for overlapping supplies. A nearest-distance indicator describes proximity but not capacity; a provider ratio assumes meaningful area boundaries; 2SFCA/E2SFCA depends on catchment thresholds, distance decay and competing population; network travel time depends on mode, connectivity and time. Consider rivers, road barriers, urban-rural variation, cross-boundary providers and centroid error before selecting the model. Compare a scientifically plausible alternative where its assumptions could change the decision. Report modeled *potential* accessibility unless evidence supports service utilization or individual access, and do not claim one method is universally superior.

## References and limits

- McGrail, M. R. (2012). “Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements.” *International Journal of Health Geographics*, 11:50. https://doi.org/10.1186/1476-072x-11-50 — health accessibility construct, 2SFCA steps/assumptions, and comparison of decay/catchment enhancements.
- GeoPandas user guide, “Projections.” https://geopandas.org/en/stable/docs/user_guide/projections.html — CRS semantics; consult the documentation version matching the installed package.

This skill provides methodological and coding guidance, not jurisdiction-specific privacy, licensing, professional, accessibility, or regulatory advice. Obtain local data-governance and subject-matter review before operational use.

## Decision rules and supporting evidence

### choose-construct-not-brand

When: A task asks for healthcare access and the intended construct, target population, service type, or available data may differ.

Action: Define whether the output should represent proximity, potential supply relative to demand, or a broader access dimension; select the simplest indicator that matches. Use nearest travel time/distance for proximity questions, provider-per-population only for explicit administrative units and constrained local markets, and floating-catchment/gravity methods when overlapping choice and supply-demand competition are part of the construct. Describe the indicator as modeled spatial/potential access, not realized access.

Limits: No method is universally preferred. Administrative ratios are boundary-sensitive and can miss cross-boundary choice; a 2SFCA score does not measure affordability, quality, appointment availability, preferences, or utilization. Explain units and assumptions; compare methods if policy conclusions turn on choices.

Check: Confirm the named indicator, numerator/denominator, travel measure, service type, and interpretation answer the question. Ensure no result is labeled overall or realized access unless non-spatial dimensions are actually measured.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50)

### impedance-and-crs

When: You compute proximity, distance/time catchments, or origin-destination flows from spatial data.

Action: Choose the impedance to match the travel behavior and decision: prefer mode-specific network travel time where defensible; use network distance or geodesic/planar distance only when justified and label it. Keep origin and destination definitions explicit (e.g., population-weighted grid point versus centroid; facility entrance versus geocoded address). Verify source/target CRS, transform rather than relabel, use an appropriate projected CRS for planar distances/areas, and use routing-network or validated travel matrices for travel time. Include a study-area buffer or cross-boundary providers where plausible.

Limits: Straight-line distance is not travel time; routing results depend on network completeness, mode, speeds, turn restrictions, ferry/barrier handling, departure time, and access legs. Centroid distances hide within-area variation. CRS assignment does not reproject coordinates. A threshold creates a hard edge; impedance/catchment choice should be sensitivity-tested.

Check: Check CRS objects and units before measuring; manually inspect sample routes and edge-of-coverage pairs; count missing/unroutable OD pairs separately from beyond-cutoff pairs; test alternative plausible thresholds or impedance assumptions.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50)

### construct-supply-demand

When: A capacity-adjusted indicator or 2SFCA-family score is requested, or facility counts are proposed as a proxy for service availability.

Action: Use comparable service-specific supply units (e.g., clinician FTE, appointment capacity, beds relevant to the service) and population demand matched to eligibility/need when possible. Standard 2SFCA steps: for each provider j compute Rj = S_j / Σ_i(P_i w_ij); for each population location i compute A_i = Σ_j(R_j w_ij), where w_ij is zero outside the catchment and otherwise a documented distance-decay weight (binary for conventional 2SFCA). Treat population and supply definitions, dates, and units as part of the indicator, not incidental fields. If capacity/demand is missing, provide an explicitly labeled simpler proxy or descriptive proximity result, not a fabricated capacity-adjusted score.

Limits: Facility counts assume equal capacity unless otherwise corrected. Population total may poorly represent service-specific need, commuters, age groups, insurance/eligibility, or utilization. 2SFCA allocates potential competition, not actual patient flows; an unserved or missing facility record is not zero capacity. Do not convert blank/suppressed data to zero without source-specific justification.

Check: Audit provider duplicates and inactive status, capacity units/date, population totals and subgroup denominators, and OD coverage. On a hand-sized fixture, verify step 1 denominators and step 2 sums; confirm scores change sensibly under doubled supply or demand and are invariant to row order.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50)

### validate-and-interpret

When: A Python workflow produces accessibility outputs for mapping, ranking, resource allocation, or population comparison.

Action: Use explicit stable IDs and validated joins; document input vintages, service categories, CRS, network/mode, impedance units, threshold/decay, and no-data treatment. Check duplicates, geometry validity, coordinate plausibility, population conservation, join cardinalities, routing coverage, and score range/units. Test a tiny hand-calculable case and invariants (row order does not matter; increasing one provider's supply cannot lower reachable scores under fixed nonnegative weights). Inspect maps and selected OD paths, and rerun sensitivity settings.

Limits: Visual plausibility is not proof. A map cannot diagnose all suppressed data, geocoding, network, or denominator issues. Keep 0 (measured none) distinct from NaN (unknown), unreachable, suppressed, and out-of-study-area. Reprojection with set_crs is not a coordinate transformation; software APIs vary by installed versions.

Check: Assert CRS equality or explicit transforms, join row counts and unique-key expectations, valid/nonempty geometries, nonnegative finite demand/supply, and OD coverage; compare sample calculations by hand; review maps and descriptive distributions; record the exact software/data versions.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html)

### equity-and-claims

When: You compare communities, report gaps, map low/high access, or translate modeled scores into planning or health claims.

Action: Interpret scores only as the specific spatial opportunity or potential supply measure defined. Report denominator/population subgroup, service and mode, uncertainty, spatial scale, data dates, and modeling assumptions. Check whether results vary by subgroup and avoid ecological inference; pair geographic access with affordability, quality, availability/appointments, cultural acceptability, and actual-use evidence when the policy claim concerns those dimensions. Suppressed or missing subgroup data should be disclosed, not treated as evidence of no need.

Limits: Do not infer that a location's modeled accessibility implies an individual's ability to obtain care, actual utilization, or better health outcomes. Administrative averages can mask within-area inequity. A high score for one service type cannot be generalized to all healthcare.

Check: Ensure every conclusion is traceable to the measured indicator and denominator; check subgroup definitions/coverage and within-area resolution; state unmeasured dimensions and distinguish association, potential access, use, and outcomes.

Sources: [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50), [Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements](https://doi.org/10.1186/1476-072x-11-50)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Geographic accessibility concepts and 2SFCA guidance are supported by a peer-reviewed methods assessment, but no independent subject-matter review or independently supplied reference suite was available.
- The included helper computes an abstract weighted 2SFCA from a complete OD matrix; it does not validate facility/population source quality, GIS geometries, CRS, routing, health need, or local regulatory requirements.
- Self-authored helper tests establish behavior on fixtures only; they do not validate real-world indicators, travel-time sources, or general accuracy.
