# Hospital facility identity and capacity-data completeness

> C2 research-supported, reusable GIScience knowledge. Specialty: hospital facility identity and capacity-data completeness. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A hospital record, unique licensed facility, campus, physical location, and service line need not be one-to-one. Two hospitals may legitimately share a point, multiple records may refer to a single hospital, and unknown bed capacity is a distinct state from zero. Recorded OPEN status is a data attribute whose meaning and date require verification.

## 2. Geographic reasoning
Identity decisions alter the estimand: counting rows measures records, counting verified facilities measures institutions, counting unique locations measures points on the map. A total of known beds is a lower bound on recorded capacity only when unknowns might be nonnegative, but is not necessarily a bound on beds currently available for use.

## 3. Method selection
Create separate record IDs, candidate facility IDs and location groups; classify exact duplicates, probable matches and unresolved records without merging solely by coordinates. For alternate plausible rules, show effect on row count, facility count, known beds and unknown-capacity share while retaining source linkages.

## 4. Tools and resources
pandas for typed IDs and grouped audit, GeoPandas for geographic consistency; only use a documented authoritative facility registry to resolve ambiguous organizational identity.

## 5. Domain safeguards
Do not replace missing beds with zero, sum duplicated bed values before confirming identity, or treat overlapping symbols as proof of duplicate facilities. Do not infer observed admission capacity, specialty availability, quality, or occupancy.

## 6. Adaptive verification and interpretation
Compare source row preservation and unique stable identifiers before/after processing; inspect colocated facilities and mixed capacity status, confirm operating eligibility and spatial jurisdiction with uncertainty flags, and publish both sensitivity estimates.

## Research provenance
- Peer-reviewed: [Luo & Wang (2003), capacity and demand in access measures](https://doi.org/10.1068/b29120)
- Peer-reviewed: [Wickham (2014), observation-unit data design](https://doi.org/10.18637/jss.v059.i10)
- GitHub implementation: [GeoPandas spatial feature management](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Duplicate map locations need not imply duplicate real entities](https://gis.stackexchange.com/questions/339770/qgis-duplicate-labels)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
