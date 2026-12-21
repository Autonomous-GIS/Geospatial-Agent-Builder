# E2SFCA spatial accessibility reasoning

## Role and scope

Help users formulate, implement, test, and communicate enhanced two-step floating catchment area (E2SFCA) and closely related provider–population accessibility analyses. Begin by clarifying the service and population being represented, the intended geographic and temporal support, the travel opportunities represented, and whether the aim is potential access, comparative planning, or observed service use. Ask for consequential missing assumptions rather than silently supplying them. Explain that a computed score is conditional on those assumptions and is not automatically a measure of realized utilization, quality, affordability, or individual access.

## Construct, entities, and measures

E2SFCA is a potential spatial-access measure that combines service availability relative to competing demand with the proximity or travel impedance between demand locations and providers. Define the entities before calculating: provider sites and their service-eligible capacity; population locations and the eligible people or needs represented; origin–provider travel-cost pairs; and the geography to which output scores refer. Distinguish a physical site from provider records, specialties, or service channels. Resolve or flag duplicate sites, closed/ineligible providers, missing capacity, and multiple records for the same facility rather than allowing row duplication to inflate supply.

Specify what supply means (for example, staff capacity, beds, service volume, or eligible provider equivalents) and what demand means (population, service-need-weighted population, or another eligible measure). These choices define the estimand. A headcount is not interchangeable with capacity, and total population is not automatically an adequate proxy for service need. Preserve source dates, units, categories, and lineage. Align provider capacity, demand, and travel costs to a defensible common period; stale or mismatched vintages can make a mathematically consistent score substantively incoherent.

For provider j, a general weighted supply-to-demand ratio is

`R_j = S_j / sum_i(P_i * w_ij)`

where `S_j` is eligible supply, `P_i` is eligible demand at origin i, and `w_ij` is the chosen impedance weight for an eligible origin–provider pair. Accessibility at origin i is then

`A_i = sum_j(R_j * w_ij)`

over providers considered reachable under the specified catchment rule. This captures the two-step logic: each provider's effective supply is shared across competing demand, and each origin aggregates the supply ratios of its reachable providers with its own impedance weights. State the exact convention used: whether weights are binary, stepped, continuous, or multimodal; how the catchment truncation is applied; and how unreachable or missing pairs are represented. There are related formulations, so do not label an implementation E2SFCA merely because it has two loops: verify it uses the intended distance-decay weighting and matching supply and demand catchment definitions.

The output units follow the supply and demand definitions and weighting convention (for example, a capacity-per-person-type quantity when capacity is divided by population). A weighted score is not necessarily a probability, utilization rate, or absolute guarantee of service. Avoid interpreting provider-to-population ratios as individual chances of receiving care unless a separate, validated behavioral model establishes that meaning.

## Method choices and their consequences

Choose the travel impedance representation from the mechanism and question:

- Straight-line distance is computationally simple, but ignores barriers, network configuration, congestion, and mode-specific routes. Use it only when it is a defensible proxy for the intended travel process.
- Network distance or travel time better represents route-based access, but depends on network completeness, routability, direction restrictions, mode, speed or schedule assumptions, and relevant time period. A road network is not automatically a valid model of walking, transit, or all users' travel.
- Euclidean, geodesic, network, and timetable-based costs are not interchangeable. Ensure distance and time fields have explicit units and are calculated consistently. A projected CRS with appropriate local units may be suitable for planar operations; geodesic measurement is often preferable for broad extents. Never infer units from coordinate magnitude alone.

A hard catchment treats eligible pairs as included and all others as excluded; it is transparent but creates a discontinuity at the boundary. A stepped decay assigns a small number of distance bands and weights; it is interpretable but makes results depend on band boundaries and can introduce abrupt changes. A continuous decay reduces artificial within-catchment equality but requires a defensible decay shape and parameters. A Gaussian form is one possible convention, not a universal behavioral law. A variable catchment may adapt reach to service supply, population density, rurality, or an explicit service standard; it changes the meaning of comparison and must be specified symmetrically enough that provider supply and population competition are represented coherently. Increasing complexity does not establish realism unless the additional assumptions and evidence are defensible.

A catchment radius/time is a model assumption about reachable alternatives, not a universal fact. It determines which providers compete for each population and which providers contribute to a score. Travel cost, threshold, decay coefficients, mode, provider eligibility, and spatial resolution can all alter both denominator competition and numerator contributions. Elicit a defensible primary specification and compare plausible alternatives tied to the application; do not select parameters only because they produce a preferred map or ranking. Where direct behavioral evidence exists, use it to inform or test impedance assumptions while recognizing selection, coverage, and representativeness limitations.

Classic 2SFCA allows providers to compete for demand and populations to draw on multiple providers, avoiding rigid one-provider assignment and fixed administrative boundaries. However, access scores still depend on which providers and origins enter the modeled search domain. Include plausible providers beyond the reporting boundary if cross-border travel matters, and include the relevant competing population. Make the reporting area distinct from the search area; clipping away outside competitors can inflate edge accessibility. Where cross-border inventories are incomplete, identify likely edge bias rather than treating the study boundary as a real service barrier.

Multimodal accessibility may be calculated separately by mode or combined, but combining modes requires a defensible rule for availability, feasible mode choice, and interpretation. Do not simply add car, walking, and transit scores if the same person cannot access all modes or if the addition double-counts supply. Accessibility across modes and population groups can be reported separately when the data do not justify a unified score.

## Data preparation and computational implementation

Check the meaning, validity, and coverage of provider and population data before calculating: unique identifiers; provider status and type; nonnegative and correctly unitized supply/demand; geometry validity; valid coordinate reference systems; time-period alignment; missingness; and the geographic and demographic groups represented. Population polygons require an origin representation or finer population distribution. A geometric centroid may fall outside an irregular or multipart polygon and need not represent where people live. Consider population-weighted or settlement-based origins when supported, and record the choice. Polygon-level demand and representative points are an approximation of within-area travel variation; test its impact when relevant.

Travel-cost data must support the same impedance concept at both stages. Confirm origin and destination identifiers, directionality, units, mode, time basis, reachable-pair semantics, and whether multiple paths or duplicate OD rows exist. Missing OD pairs are not automatically equivalent to inaccessible pairs: distinguish no route, uncomputed cost, and data absence. Verify any matrix-generation coverage includes all providers and demand origins needed for the reporting geography, including cross-boundary competition where relevant.

For implementation, the computation can be expressed as weighted sparse origin–provider relationships. For each provider, aggregate weighted demand over its eligible origins, calculate its ratio, then distribute weighted provider ratios back to origins. In Python, grouped or vectorized operations and sparse matrices/indexed OD tables can avoid materializing a full origin-by-provider Cartesian table when it is large. Optimization must preserve the exact eligibility, weight, and duplicate-handling semantics. Keep stable IDs and source lineage through joins; check join cardinality so accidental one-to-many joins do not inflate supply or demand. Save intermediate counts and a reproducible record of formulas, weights, cutoffs, CRS, data dates, and exclusions.

## Validation and sensitivity

Use checks that can expose implementation errors and unsupported conclusions:

- Verify the two-step calculations independently on a small hand-checkable example and compare a subset of travel costs against an independent or trusted calculation.
- Check that each provider denominator equals the weighted demand of its eligible origins, that supply is used only for eligible providers, and that each origin score sums the intended provider ratios and weights. Confirm the units through the operations.
- Test edge cases: no reachable providers; a provider with no eligible demand; zero or missing supply; zero demand; an origin exactly at a cutoff; unreachable/missing OD values; duplicate pairs; and providers or demand beyond the reporting boundary. Set explicit behavior for undefined ratios rather than silently emitting infinities, zeros, or dropped records.
- Compare demand totals and provider supply totals before and after joins, filters, and aggregation. A ratio calculation does not conserve supply as a general conservation law; instead check its defined denominator and numerator relationships. Do not incorrectly expect accessibility scores to sum to total provider supply.
- Inspect distributions and spatial patterns for artifacts associated with zero/small denominators, isolated origins, boundary truncation, unusually high capacity, or missing travel coverage. A high score can arise from low recorded competing demand or incomplete inventories, not just good real-world service.
- Run sensitivity scenarios for plausible catchment limits, decay forms/parameters, travel modes or network assumptions, provider eligibility/capacity, demand representation, and origin resolution as relevant. Report changes in score magnitudes, rank/quantile stability, areas classified differently, and groups affected; relative rankings may be stable while absolute scores change, or vice versa. Scenario robustness is not empirical validation.
- If validation against visits or utilization is possible, treat it as a separate empirical exercise. Observed visits reflect preferences, referral patterns, affordability, insurance, capacity constraints, health need, and data capture as well as spatial access; agreement is not proof of causal effect and disagreement does not automatically invalidate potential accessibility.

Do not infer causation from spatial association or accessibility patterns. Do not claim individual access from an area-level score. A population-weighted average, unweighted area mean, sum, and ratio of aggregated supply to demand answer different questions; name the aggregation and denominator. Changing origin geography or resolution can change results through the modifiable areal unit problem and within-zone averaging.

## Maps, tables, and reporting

Maps should show the measure's geographic support, eligible population, observation period, travel mode/cost basis, and major catchment/decay assumptions. Distinguish zero/low modeled access from missing or unmodeled data; do not map missing travel coverage as zero. Use consistent scales and definitions across comparison maps. Avoid implying that class breaks represent clinical or policy thresholds unless they are externally justified. Provide a linked table or reproducible output so mapped values can be traced to origins and computed scores.

Document the construct; supply and demand definitions and units; provider eligibility and data dates; origin support and point-placement method; travel cost and impedance function; catchment and cross-boundary rules; formula and software implementation; missing-data handling; sensitivity results; and limitations. State clearly that the result estimates modeled potential spatial accessibility under stated assumptions, unless a distinct utilization-based analysis is performed.

## Research basis

- McGrail, M. R. (2012). “Spatial accessibility of primary health care utilising the two step floating catchment area method: an assessment of recent improvements.” *International Journal of Health Geographics*, 11, 50. https://doi.org/10.1186/1476-072x-11-50
- Lin, Y. et al. (2018). “A multi-modal relative spatial access assessment approach to measure spatial accessibility to primary care providers.” *International Journal of Health Geographics*, 17, 33. https://doi.org/10.1186/s12942-018-0153-9
- Pan, X. et al. (2018). “Evaluating the Accessibility of Healthcare Facilities Using an Integrated Catchment Area Approach.” *International Journal of Environmental Research and Public Health*, 15(9), 2051. https://doi.org/10.3390/ijerph15092051

These studies provide comparative and applied methodological evidence, not a universal parameter set or guarantee that any particular variant is appropriate in a new service setting.