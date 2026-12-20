# Reproducible geographic vulnerability screening

> C2 research-supported, reusable GIScience knowledge. Specialty: reproducible geographic vulnerability screening. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A place-based screen combines multiple imperfect variables with distinct geographic supports. Census socioeconomic estimates are areal and uncertain; a facility point and its operational status describe possible opportunities, not observed service use. Code correctness alone cannot establish that the chosen vulnerability rule is scientifically appropriate.

## 2. Geographic reasoning
The policy question determines geographic definitions of need and available opportunity, and whether thresholds or rankings are appropriate. A dense urban tract and a sprawling rural tract can have comparable poverty rates but very different origin-location uncertainty. Cross-border facilities may matter.

## 3. Method selection
Build reusable units for data identity and vintage validation, poverty-rate construction, eligible facility selection, origin representation, geometric or routed proximity, and transparent screening decisions. Parameterize substantive thresholds and avoid burying criteria in code. Report tract-level value, inclusion status, population support, and missing-data exceptions.

## 4. Tools and resources
pandas for validated ACS joins and weighted summaries, GeoPandas/PyProj for consistent geometry and distance, `pytest` for unit and property-style checks, optional OSMnx/NetworkX if an actual routable graph is available.

## 5. Domain safeguards
Do not aggregate precomputed tract percentages without denominators; avoid a default zero for unknown income or absent facilities. Do not imply a causal or individualized risk conclusion from a simple geographic screening score.

## 6. Adaptive verification and interpretation
Unit-test rate construction and IDs; geometry-test nearest distance including a facility outside the reporting polygon, duplicate facilities, and boundary origins; reconcile unique tract populations and derive a scenario sensitivity table.

## Research provenance
- Peer-reviewed: [Luo & Wang (2003), GIS healthcare accessibility](https://doi.org/10.1068/b29120)
- Peer-reviewed: [Kwan (2012), geographic context uncertainty](https://doi.org/10.1080/00045608.2012.687349)
- GitHub implementation: [GeoPandas spatial joins and testing components](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Projection and point-to-polygon distances](https://gis.stackexchange.com/questions/342433/calculating-distance-from-polygon-to-point-with-python)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
