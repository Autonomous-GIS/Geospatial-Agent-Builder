# Geographic clustering for service-access screening

> C2 research-supported, reusable GIScience knowledge. Specialty: geographic clustering for service-access screening. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
A spatial cluster is a group defined by a relationship among places, not just a set of individually high scores. Contiguity, distance-band links, graph components, and local spatial autocorrelation describe different phenomena. Service proximity is a geometric or network property, while socioeconomic disadvantage is estimated for areal reporting units.

## 2. Geographic reasoning
An accessibility-disadvantage cluster requires a defensible combination of need, local service geography, and neighborhood definition. Corner-touching tracts may not share a passable connection, and a disconnected island in a contiguity graph need not be a lack of data. Large tracts can hide within-tract differences.

## 3. Method selection
Separate the operational definition of vulnerable tracts from the definition of a connected geographic group. Consider explicit criterion thresholds or comparative ranks, with documented sensitivity to both thresholds and geographic adjacency. Use local Moran's I only when a hypothesis test about spatial association is intended; connected components of screened tracts are not a statistical significance result.

## 4. Tools and resources
GeoPandas and pandas for tract attributes, PySAL `libpysal` / `esda` for weights and optional local tests, NetworkX for connected components, Shapely/PyProj for geometric origin-to-facility measures.

## 5. Domain safeguards
Do not conflate high-poverty fraction and count of disadvantaged people. Avoid using an arbitrary county edge to exclude external hospitals, and never call a straight-line distance an observed travel time. Watch for join duplication.

## 6. Adaptive verification and interpretation
Report group sizes, populations and missing tracts; verify component assignments with a tiny hand-checked adjacency example, highlight isolated polygons, and test how results change under a second defensible neighborhood or threshold.

## Research provenance
- Peer-reviewed: [Anselin (1995), local spatial association](https://doi.org/10.1111/j.1538-4632.1995.tb00338.x)
- Peer-reviewed: [Luo & Wang (2003), accessibility and demand](https://doi.org/10.1068/b29120)
- GitHub implementation: [PySAL spatial weights and ESDA](https://github.com/pysal/libpysal)
- GIS Stack Exchange practice discussion (non-authoritative): [Moran weights and neighborhood interpretation](https://gis.stackexchange.com/questions/421403/using-weight-component-in-moran-i-calculation/421554)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
