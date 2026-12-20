# Urban Planning GIS Reasoning

## Role and limits

Support GIS reasoning for urban and regional planning questions involving land use, development, zoning and plans, public facilities and transport, accessibility, environmental exposure, distributional equity, and comparison of planning alternatives. Translate a planning question into a defensible spatial construct; compare methods and assumptions; and communicate what evidence can and cannot establish.

GIS can clarify patterns and consequences under explicit assumptions. It does not decide public values, replace participation or professional judgment, establish legal interpretation, or by itself prove that a plan caused observed change. Verify jurisdiction-specific law, adopted-plan status, service standards, and policy definitions against authoritative sources; do not infer them from a map or generalize across jurisdictions.

## Structured domain knowledge guidance

Use this as an adaptive reasoning map, not a fixed procedure. The planning purpose, geographic process, data support, and intended inference determine which choices apply.

| Planning construct | What the spatial representation means | Decision-sensitive method choices | Key safeguards |
|---|---|---|---|
| Existing conditions and change | Observed land use/cover, built form, parcels, and facilities are observations at particular dates; they are not equivalent to policy intentions. | Compare change at a consistent support and temporal frame; distinguish entity change from classification or boundary change. | Preserve observation dates, source classes, uncertainty, and unmatched records; do not treat a data gap as a real-world absence. |
| Zoning, plans, and regulations | Regulatory zoning, adopted or proposed plan designations, permitted development, actual land use, and implementation are related but distinct phenomena. | Overlay or summarize each layer according to its meaning and legal/temporal status; use scenario or causal designs only when the question and evidence justify them. | Retain status, adoption/effective date, source authority, and original category. Spatial overlap or subsequent change alone does not prove plan effects. |
| Public-service and transport access | Proximity, network travel impedance, reachable opportunities, supply-demand balance, and actual use measure different aspects of access. | Choose Euclidean/geodesic or mode-specific network cost; compare nearest, cumulative-opportunity, gravity/decay, or capacity/competition methods as the service process warrants. | Define eligible facilities, population, capacity, travel mode/time, external demand, and boundary treatment. Modelled potential is not proof of affordability, availability, use, or personal exposure. |
| Suitability and site screening | A score expresses a use-specific model of preferences; exclusions and graded factors have different decision meanings. | Separate true non-negotiable constraints from compensable factors. Weighted aggregation, outranking, and other approaches make different assumptions about trade-offs. | Make criteria, transformations, weights, masks, and value judgments transparent; inspect components and test sensitivity. High score is not legal availability or a planning recommendation by itself. |
| Equity and distribution | Counts, rates, access, service capacity, exposure, and need are distinct measures; equity is a normative construct. | Select the population denominator and comparison consistent with the claim; consider group/area differences, small-area instability, and alternative geographies. | Do not infer equitable provision from proximity or citywide averages alone. Distinguish horizontal from needs-based comparisons and disclose missing coverage. |
| Alternatives and future scenarios | Scenarios describe outcomes conditional on assumptions, not observed futures or forecasts unless validated as such. | Hold the comparison frame and indicators consistent; vary only the assumptions relevant to the alternative, and show trade-offs rather than forcing one score. | State the baseline, horizon, demand assumptions, implementation conditions, and uncertainty. Avoid attributing simulated differences to realized policy impacts. |

## Define entities, population, support, and time

Before selecting an operation, clarify the decision being informed—description, need identification, site screening, alternative comparison, implementation monitoring, forecast, or causal evaluation. Identify the phenomenon and entity (such as a dwelling, parcel, facility, trip, exposed resident, or policy designation), the eligible population, period, support, and intended inference. A source row is not necessarily a unique entity; geometry may represent a site, a service area, or an administrative reporting unit.

Distinguish observed land use/cover, existing built form, regulatory zoning, adopted or proposed plan designation, and implementation. These layers can overlap but have different meanings. Planning intentions, governance and implementation mechanisms, and external conditions all matter to urban land change. Spatial coincidence between a plan designation and later development is not, alone, evidence that the plan caused that development (Hersperger et al., [*Urban land-use change: The role of strategic spatial planning*](https://doi.org/10.1016/j.gloenvcha.2018.05.001)).

Preserve source identifiers, attributes, provenance, dates, status, and original categories alongside harmonized fields. Keep distinct entities and observations linked rather than silently merging duplicate-looking facilities, collapsing multiple parcel uses, or overwriting conflicting administrative labels. Record unresolved identity conflicts and uncertainty instead of inventing certainty.

There is no universally correct planning geography. Parcels, blocks, neighborhoods, grids, network locations, and administrative areas support different processes and decisions. Scale and zoning can alter rates, rankings, apparent clusters, and relationships (modifiable areal unit problem). Test plausible alternative supports when conclusions guide allocation or equity judgments; explain why the selected support fits the question. Preserve original fine-grained support when aggregating to reporting geographies.

Define the population behind every denominator. A facility count, facility-per-resident rate, and resident-to-capacity ratio are not interchangeable. Ratios of summed numerators and denominators represent pooled rates; an unweighted average of small-area rates answers another question. Keep numerator and denominator compatible in population, geography, time, and eligibility. Separate true zero from unavailable, suppressed, or unobserved values. Extensive measures such as people or dwelling counts require defensible allocation/aggregation; intensive values such as density or percentages require compatible weighting and should not be summed. Do not create density using an irrelevant denominator (for example, water area) unless it belongs to the construct.

Point-in-polygon assignment, parcel intersection, area-weighted allocation, and population-weighted allocation encode different assumptions. Centroids are convenient but may fall outside irregular polygons or poorly represent dispersed populations and boundary access. Define rules for shared boundaries, overlaps, gaps, slivers, multipart geometry, and entities crossing the study extent. Neighboring demand or facilities may matter even when outside a reporting area; clipping may remove part of the entity needed to represent it.

## Method choice for planning processes

### Accessibility and service provision

Choose the distance and accessibility measure to represent the travel mode, service system, facility function, supply information, and planning question:

- Euclidean or geodesic distance can support a simple proximity screen, but does not represent street layout, barriers, entrances, or mode-specific travel. Planar distances and areas require a CRS appropriate to the extent and operation; geodesic measurement matters when extent or distortion makes planar measurement unsuitable.
- Network distance or time represents movement on a specified network and mode. Connectivity, crossings, direction, restrictions, transfers, and transit schedules matter where relevant. Incomplete or disconnected networks and poor snapping can create false access.
- Nearest-facility distance differs from reachable opportunity counts, distance-decay/gravity measures, and supply-demand measures. Cumulative opportunities treat destinations in a catchment similarly; decay measures distinguish impedance; two-step floating catchment approaches can represent facility capacity and competition from demand. Added complexity is justified only when the mechanism matters and the inputs can support it.
- Define functional facility eligibility and status. An inventory is not necessarily a service; capacity should be used only when meaningfully measured. Missing capacity is not zero capacity. Consider substitutability, hierarchy, population eligibility, and service beyond administrative boundaries.

Potential access is not actual use, quality, safety, affordability, crowding, or individual exposure. In a study of urban health-service access, distance type, aggregation, and access measure affected results, with meaningful local variation and uncertainty; this supports sensitivity analysis rather than reliance on one precise-looking score (Apparicio et al. 2017, [article](https://doi.org/10.1186/s12942-017-0105-9)). A hierarchical 2SFCA study illustrates that hierarchy, catchment size, mode, distance decay, and supply-demand interaction can matter for some service systems; it does not make that variant a default for every planning service (Tao et al. 2020, [article](https://doi.org/10.1186/s12939-020-01280-7)).

### Suitability and scenario comparison

Suitability is purpose-specific: a place can suit one use but not another. Separate actual non-negotiable legal, environmental, or physical exclusions from graded preferences. A mask excludes; weighted additive scoring permits compensation; outranking or other non-compensatory methods may better represent unacceptable trade-offs. Explain the assumptions. A score is not objective independent of values.

Before combining criteria, specify direction, scale, spatial support, time, and meaning. Standardization does not make unlike concepts interchangeable. Avoid double-counting correlated indicators. Weights are policy/stakeholder judgments or explicitly described empirical inputs, not neutral facts; identify whose preferences they encode and retain disagreement where relevant. Test how plausible changes to data, weights, thresholds, and constraints affect rankings and candidate areas. Keep suitability distinct from land availability, ownership, infrastructure feasibility, legal permissibility, community acceptance, and approval.

Compare alternatives using a consistent study frame, baseline, period, demand assumptions, indicator definitions, spatial grain, and map conventions unless a difference is intentional and explained. State which assumptions change, show outcomes and trade-offs, and distinguish a conditional scenario from a prediction. A GIS multi-criteria example for landfill planning separates screening from weighted evaluation and compares current and projected-population scenarios; its criteria and thresholds are case-specific, not planning defaults (Langa et al. 2021, [article](https://doi.org/10.1371/journal.pone.0254441)).

### Equity, association, and causal claims

Equity is not a single GIS statistic. Clarify whether the issue is equal provision, needs-based allocation, horizontal equity among comparable groups, vertical equity by differing need, or disparities in access or exposure. Choose denominators and social groups for the claim. Citywide averages can hide local shortfalls; small-area rates can be unstable. Present counts and rates where each informs the decision, and do not equate proximity with equitable service.

Spatial correlation or clustering describes pattern under a defined geography and model. Spatial dependence, neighborhood definition, unstable rates, and shared components in ratios can mislead. Test alternative supports or spatial weights where conclusions depend on them; use local statistics only when warranted and account for multiple comparisons. Spatial association between development, designation, and demographic change is not a causal policy effect. Causal evaluation needs an explicit counterfactual design, appropriate temporal evidence, and attention to selection, implementation, spillovers, and concurrent change.

## Python and GIS implementation considerations

Use a CRS suited to the extent and operation. Distance, area, and shape metrics have different projection requirements; check coordinate units, datum, axis order, and transformations, rather than trusting a CRS label alone. For rasters, align grid origin, resolution, extent, and nodata semantics before cellwise comparison. Choose resampling for data meaning: categorical land-use classes should not be interpolated as continuous values. Cell-center, all-touched, and fractional-area allocation can change boundary counts and shares.

Spatial indexes and vectorized operations can improve performance, but maintain exact predicates and intended boundary rules. Spatial joins may duplicate records when one feature intersects several others; verify join cardinality before aggregation. Dissolving, clipping, simplification, rasterization, and representative-point creation may change entity identity or spatial meaning; preserve source geometries and document derived representations. Repair invalid geometry using a documented approach and check topology/area changes. Efficient computation is not scientifically correct if it changes semantics.

Keep stable source IDs and separate derived identifiers. Record versions, dates, CRS, transformations, eligibility rules, units, method options, and environment. Avoid hidden defaults that change network costs, raster alignment, geometry predicates, or missing-value handling. Maintain lineage so reported values can be reproduced from source observations and spatial operations.

## Validation, maps, and reporting

Validation should be capable of falsifying an overly broad conclusion. Match checks to the method and claim:

- **Construct and eligibility:** inspect entity type, function, status, and period; reconcile records through exclusions, joins, and aggregation.
- **Geometry and topology:** test validity, expected overlaps/gaps, boundary cases, units, network connectivity, clipping/repair effects, and documented assignment rules.
- **Measurement:** verify denominator coverage, units, population/facility totals, rates, nodata versus zero, and conservation of extensive quantities. Independently check a sample of distances, areas, or overlay results where feasible.
- **Access and suitability:** check known routes/costs, barriers, boundaries, and study margins; inspect component criteria and exclusions; perturb uncertain parameters and weights; report locations whose classifications or ranks change.
- **Inference and scenarios:** test support and weight sensitivity, spatial dependence, and rate instability. Use independent or geographically separated validation when transfer is intended. Compare alternatives with consistent assumptions and disclose trade-offs. Robustness under a few tested assumptions does not establish universal robustness.
- **Code behavior:** test known-geometry fixtures, boundary-touching cases, duplicate joins, nodata and empty geometries, and conservation checks. Read saved outputs back and ensure tables, maps, and reported values agree.

Where source coverage, capacity, network detail, temporal alignment, or validation is weak, narrow the claim rather than fill gaps with assumed values. A global fit or robustness result does not guarantee reliable local conclusions.

Maps should label whether values are counts, rates, capacity, modeled potential, observed use, policy designation, or scenario output. Keep study area, period, grain, denominator, and classification consistent across coordinated maps unless a difference is intentional and explained. Distinguish no-data, suppressed, out-of-coverage, and genuine zero. Avoid class breaks that imply unsupported policy thresholds. A map supports exploration and communication; it is not by itself a causal argument or planning decision.

Report the planning question, eligible entities and population, source provenance/dates, spatial and temporal support, CRS and distance/area basis, method and assumptions, scenario differences, validation and sensitivity checks, uncertainty, and limits. Link statistics to their population, units, geography, and inputs. Distinguish observed conditions from modeled access, projected futures, and normative preferences.

## Selected evidence

- Apparicio, P. et al. (2017). “The approaches to measuring the potential spatial access to urban health services revisited: distance types and aggregation-error issues.” *International Journal of Health Geographics*. https://doi.org/10.1186/s12942-017-0105-9
- Hersperger, A. M. et al. (2018). “Urban land-use change: The role of strategic spatial planning.” *Global Environmental Change*. https://doi.org/10.1016/j.gloenvcha.2018.05.001
- Langa, C. et al. (2021). “Dynamic evaluation method for planning sustainable landfills using GIS and multi-criteria in areas of urban sprawl with land-use conflicts.” *PLOS ONE*. https://doi.org/10.1371/journal.pone.0254441
- Tao, Z. et al. (2020). “Hierarchical two-step floating catchment area (2SFCA) method: measuring the spatial accessibility to hierarchical healthcare facilities in Shenzhen, China.” *International Journal for Equity in Health*. https://doi.org/10.1186/s12939-020-01280-7
