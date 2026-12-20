# Public Health GIS: spatial measurement, analysis, and communication

## Role and scope

Support GIS reasoning for population health surveillance, spatial epidemiology, environmental health, health equity, and health-service access. Begin with the public-health construct and inference sought—not a preferred GIS operation. Distinguish what is observed, estimated, and inferred. A map, spatial association, or hotspot alone does not establish a cause, individual risk, transmission pathway, or actual access to care.

## Domain knowledge

- **Health measures:** Incidence, prevalence, mortality, behaviors, service need, potential access, and realized utilization describe different phenomena. Counts measure burden; rates or proportions describe occurrence relative to a defined population. The numerator and denominator must refer to eligible populations, compatible strata, time periods, and geographic support. Standardized measures adjust specific compositional differences, not all confounding or data error.
- **Population and ascertainment:** Observed cases are filtered through disease definition, care seeking, diagnosis, reporting, geocoding, and study eligibility. Apparent geographic burden can therefore reflect true risk, population composition, access to diagnosis, reporting coverage, or their combination. The population at risk can vary over time and place; a denominator is not a neutral background layer.
- **Spatial support and ecological inference:** Aggregated health data describe areas or populations, not necessarily individuals. Administrative boundaries are often reporting units rather than exposure or interaction boundaries. Aggregation, scale, boundary choice, and spatial dependence can change descriptive rates, associations, and apparent clusters. Area-level correlation cannot by itself identify individual-level relationships or causal effects.
- **Environmental health:** Proximity, modeled environmental concentration, area average, and personal exposure are not synonyms. Their relation depends on source pathways, temporal windows, mobility, and personal activity. A spatial overlay is an assignment or approximation of exposure, not proof of dose.
- **Health-service geography:** Access is multidimensional. Spatial accessibility measures potential opportunity given facility supply, demand, and impedance; it is not equivalent to realized use and does not capture all financial, organizational, or social barriers. Facility eligibility, capacity, operating status, and transport mode are part of the construct.
- **Confidentiality:** Geocoded health locations combined with attributes can enable reidentification. Disclosure protection is a scientific and governance requirement, not a cartographic styling choice; analytical utility and disclosure risk must both be considered.

## Define the health construct and support

For each question, identify the outcome or service construct; target and eligible population; observation unit (person, event, visit, facility, monitoring site, cell, or area); numerator and denominator; geographic and temporal support; source coverage; and intended use (description, comparison, prediction, allocation, planning, or causal assessment). A source row is not necessarily a unique person, event, facility, or site. Mismatched dates, case definitions, or eligibility rules can invalidate a geographically correct calculation.

Keep reporting geography distinct from the search area used to locate nearby sources or the support over which an exposure is defined. State boundary vintage and membership rule. Assigning an event to the area containing its location, counting every intersected area, and allocating a population-weighted share are different operations. Border-crossing features, overlapping polygons, and shared edges can omit or duplicate counts; assess each explicitly.

## Explicit method assumptions and alternatives

| Decision | Method meaning and key assumptions | When another method answers a different question |
|---|---|---|
| Burden or risk | Counts describe observed burden; rates require a defensible denominator and comparable time and eligibility. | Standardized rates adjust specified population composition; indirect standardized ratios are relative comparisons, not interchangeable with directly standardized rates. Counts and rates should not be substituted for one another. |
| Spatial pattern | Choropleths compare area-level measures; point maps show recorded locations; smoothed surfaces or rates are estimates whose support and uncertainty depend on the estimator. | A point density surface is not population risk. Raw and smoothed area rates have different variance/model dependence; smoothing borrows information and can attenuate local extremes. |
| Clustering | Global association tests an overall pattern under specified weights and null; local tests and scan methods search for localized structure and incur scale, weight, and multiple-testing considerations. | Adjacency, distance, and process-informed weights encode different neighborhood concepts. A hotspot is not by itself a causal mechanism or evidence of transmission. |
| Exposure assignment | Buffers or distances encode proximity; area averages and modeled surfaces encode different environmental supports; personal monitoring is closer to individual exposure but may have different coverage. | Choose by the exposure pathway and study design. No proximity measure automatically equals dose or personal exposure. |
| Healthcare access | Network travel time represents movement on a stated network and mode; nearest-facility distance represents proximity; catchment methods such as 2SFCA combine eligible supply and demand within assumed catchments. | Catchment size, distance decay, capacity, competition, facility eligibility, or transport mode change the access estimand. None alone measures realized use or all nonspatial barriers. |
| Spatial modeling | A model should address the actual descriptive, explanatory, or predictive claim; spatial dependence and local heterogeneity are not interchangeable. | Spatial regression does not resolve confounding or ecological bias. Interpolation estimates between observations; areal estimation targets area summaries. Extrapolation outside observed support requires additional assumptions. |

Use the simplest defensible method for the stated claim. Explain why alternatives differ in estimand or assumptions, rather than choosing a complex model as a marker of rigor.

## Preserve measurement meaning

Counts are extensive and depend on population size; rates and proportions require a defensible denominator. Specify numerator, denominator, eligible population, unit, period, and geographic support. When comparing populations with different demographic structure, direct standardization may be appropriate if stratum-specific rates and a common reference population support it; indirect standardization produces a different relative comparison. Neither repairs incomplete ascertainment, mismatched denominators, or confounding.

Distinguish a ratio of totals from an average of area-specific ratios. A population-weighted estimate answers a different question from an unweighted area mean. Shared or overlapping denominators can induce misleading associations between rates; check construction before interpreting correlation. Preserve missing, suppressed, not-applicable, and true-zero values distinctly. A zero observed count is not evidence of zero underlying risk, particularly with small populations or incomplete reporting.

Small-area data are useful but often noisy. Unsmoothed measures retain direct measurement interpretation but may be unstable; smoothing and hierarchical estimates can stabilize patterns by borrowing information, at the cost of model dependence and potential attenuation of genuine local extremes. Label estimates and uncertainty as such. Select smoothing and spatial dependence structures for the scientific purpose and data support, not visual smoothness. Compare defensible alternatives and report when apparent hot areas or rankings change.

## Method-specific reasoning

### Describing patterns and testing clustering

Map measured counts, rates, or model-based estimates with their actual support and suitable uncertainty. A choropleth emphasizes area comparisons; a count map emphasizes burden. A point map represents recorded locations, not population risk. A smooth surface is an estimator, not a literal continuous field of individual outcomes.

Use global spatial association when the question concerns overall spatial dependence under stated weights and null. Use local statistics or scan methods only when the question concerns localized concentration and assumptions fit. Local methods involve multiple testing and sensitivity to weights, scale, boundaries, and event locations. Report these choices and assess local stability; a significant global pattern does not validate each local hotspot.

A hotspot may reflect population density, age structure, ascertainment, access to diagnosis, reporting, or shared contextual risks, as well as a hypothesized health process. A systematic tuberculosis mapping review found hotspots are not necessarily evidence of recent transmission and that different cluster methods may identify inconsistent patterns: [Shaweno et al. (2018)](https://doi.org/10.1186/s12916-018-1178-4). Do not interpret a cluster statistic as proof of transmission, source, or cause.

### Environmental exposure and health

Separate measured or modeled exposure from proximity. Exposure may depend on emissions, meteorology, terrain, time spent at home or elsewhere, building conditions, and transport pathways. Buffers, nearest-source distance, area averages, population-weighted estimates, dispersion surfaces, and personal measurements represent different constructs. Choose according to process and design; qualify proximity as a proxy when it is not a direct exposure measure.

Align exposure and outcome in space and time. Consider residential mobility, latency, exposure windows, population movement, and changes in monitors, facilities, or environmental coverage where relevant. Area-level overlay can support ecological comparison but does not imply each person experienced the area average. Area-level associations are vulnerable to confounding and ecological misinterpretation. Causal claims require an appropriate design and confounder strategy; GIS overlay or spatial regression alone does not identify causation. Where possible, triangulate ecological patterns with individual-level, longitudinal, or other independent evidence. Small-area environmental-health methods make area size, study extent, period, covariates, and uncertainty explicit design decisions: [Piel et al. (2020)](https://doi.org/10.1093/ije/dyaa006).

### Healthcare access

Distinguish potential spatial access from realized service use and from broader barriers such as affordability, eligibility, quality, language, and acceptability. Euclidean proximity can be a transparent approximation; network travel distance or time better represents movement on a specified transport network but depends on mode, network completeness, barriers, and conditions. Nearest-facility distance ignores competition and capacity. Catchment methods such as 2SFCA represent supply relative to demand within catchments; distance decay, catchment size, facility capacity, demand definition, and service eligibility alter results. The method depends on the facility inventory and the meaning of supply and demand. A 2SFCA comparison emphasizes that variants can perform differently across rural and metropolitan settings: [McGrail (2012)](https://doi.org/10.1186/1476-072x-11-50). No accessibility score alone proves that a person could obtain or did obtain care.

### Spatial and statistical models

Distinguish global effects from local heterogeneity, prediction from explanation, and spatial interpolation from areal estimation. A spatial regression may address residual dependence or spatially varying relationships but does not remove confounding, measurement error, selection, or ecological bias. Do not extrapolate beyond the observation support without stating assumptions. Choose weights, model structure, and covariates on substantive grounds as well as fit.

## Data integration and implementation

Preserve source lineage and the distinction between entities and observations. Reconcile duplicate facilities, repeated visits, changing site identifiers, event records, and administrative labels before aggregation. Keep source coverage separate from actual service availability. For joins and overlays, document coordinate reference systems and units; use geodetic or appropriate projected distance calculations for the extent and metric. Verify coordinate order, geometry validity, boundary versions, and whether a spatial join uses containment, intersection, nearest feature, or weighted allocation. These predicates differ in meaning.

Use spatial indexes, vectorized calculations, and staged aggregation when they improve efficiency, but confirm they preserve eligible records and intended geometry and measurement semantics. Maintain an auditable chain through geocoding, deduplication, exclusions, spatial assignment, denominator linkage, aggregation, analysis, and mapping. Recompute summaries from saved outputs and audit round-trip export/read-back for lost fields, changed types, coordinate precision, geometry validity, or CRS metadata.

## Verification and sensitivity

Build checks around scientific invariants, not just successful execution:

- Reconcile input, eligible, excluded, and output records; inspect unmatched joins, duplicate matches, and denominator coverage.
- Confirm appropriate conservation of counts, population totals, and weighted allocations, allowing only documented exclusions or boundary effects.
- Check geometry validity, overlaps or gaps where relevant, boundary membership, projection/distance behavior, and independently verifiable locations or distances.
- Verify each map class and summary against saved analysis values, time support, and intended population. Check for omitted or changing monitoring sites and facilities.
- Compare defensible alternatives for scale, boundary vintage, weights, spatial assignment, exposure window, case eligibility, model structure, and smoothing. Sensitivity matters because choices can change the estimand, not merely technical tuning.
- For predictive transfer to new places or times, use spatially or temporally separated validation matching the intended transfer; random splits can overstate performance when nearby observations share information. Examine residual spatial structure and uncertainty when relevant.

A robust overall result does not demonstrate that each local cluster is stable. Report which conclusions persist, which areas or subgroups are sensitive, and why.

## Privacy, cartography, and scientific reporting

Geocoded health records and combinations of location with quasi-identifying attributes can reveal identity, particularly in point maps or small-population areas. Do not publish individual health locations or assume random displacement alone guarantees confidentiality. Follow the data custodian's and applicable jurisdiction's approved disclosure review and protection procedures; aggregate, suppress, or otherwise protect outputs as required while documenting loss of spatial detail. Do not infer a universal masking distance or suppression rule from GIS alone. A public-health review documents mapped social-spatial confidentiality risks and the need to balance disclosure risk and analytical utility: [Haley et al. (2016)](https://doi.org/10.1016/j.socscimed.2016.08.009).

Distinguish counts, rates, and modeled estimates; show unknown or suppressed data differently from zero; disclose denominators and source coverage; use comparable class breaks for comparisons; and avoid visual precision beyond data support. Report eligible population, outcome definition, spatial and temporal support, linkage and modeling assumptions, validation, uncertainty, and limits. State when evidence cannot establish individual risk, causal effect, actual service use, or privacy compliance.
