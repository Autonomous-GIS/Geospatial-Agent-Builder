# Hospital accessibility and service-capacity indicators

> C2 research-supported, reusable GIScience knowledge. Specialty: hospital accessibility and service-capacity indicators. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Geographic proximity, potential accessibility, realized utilization, and facility capacity are different estimands. A nearby point may represent a closed, ineligible, low-capacity, or otherwise unreachable service. Bed counts reflect recorded stock, not occupancy, staffing, specialties, emergency availability, or open beds; unknown is not zero. Census origins approximate where people live, often poorly for large heterogeneous polygons.

## 2. Geographic reasoning
Select the indicator from the decision being supported: nearest straight-line distance for a geometric screen; network travel time when a validated routable graph exists; cumulative opportunities for facility counts; or supply–demand accessibility when capacities and demand are credible. A capacity-weighted measure should reflect competition among surrounding populations, not merely add bed counts inside arbitrary circles. Include facilities outside reporting borders if reachable.

## 3. Method selection
For supply/demand approaches, consider floating-catchment or gravity models and document catchment, impedance, weighting, and duplicate-site treatment; with incomplete capacity, retain a proximity-only baseline and a sensitivity interval rather than manufacturing capacities. Compare whether apparent low-access places arise from sparse demand, small facilities, geographic barriers, or centroid artifacts.

## 4. Tools and resources
GeoPandas/Shapely for geometric screening; PyProj for measured distance; OSMnx/NetworkX only if a verified routing network and realistic travel assumptions are supplied. Build distinct facility and origin identities before any joins.

## 5. Domain safeguards
Never call a straight-line buffer a hospital service area. Do not sum facility-to-tract joins as unique facilities or covered people, use missing beds as zeros, or silently discard sites across administrative boundaries.

## 6. Adaptive verification and interpretation
Audit eligible sites, null beds, repeated locations, outside-area candidates, units, ties, and per-origin record counts. Contrast accessible-facility counts, nearest distances and known-capacity rates; state the inference permitted by each and sensitivity to representation.

## Research provenance
- Peer-reviewed: [Luo & Wang (2003), spatial healthcare access](https://doi.org/10.1068/b29120)
- Peer-reviewed: [Kwan (2012), uncertain geographic context](https://doi.org/10.1080/00045608.2012.687349)
- GitHub implementation: [GeoPandas spatial joins](https://github.com/geopandas/geopandas)
- GIS Stack Exchange practice discussion (non-authoritative): [Nearest-neighbor geometries and projection](https://gis.stackexchange.com/questions/222315/finding-nearest-point-in-other-geodataframe-using-geopandas/301935)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
