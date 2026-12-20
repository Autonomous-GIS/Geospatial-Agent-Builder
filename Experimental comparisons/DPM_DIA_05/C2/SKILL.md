# Road geometry and feature-quality assessment

> C2 research-supported, reusable GIScience knowledge. Specialty: road geometry and feature-quality assessment. Apply only what the task and data justify; never assume any one dataset or study area.

## 1. Domain knowledge
Road-vector geometry does not itself encode a routable network. Road centerlines may be fragmented at tiles or borders, multipart, coincident, repeated by source identifiers, self-crossing, or grade-separated. Geometric intersection is not proof of a physical junction when roads cross on bridges or in tunnels.

## 2. Geographic reasoning
Assess fitness for the intended computation: total centerline length primarily needs correct geometry and feature uniqueness; graph connectivity also needs correct junctions, direction, levels, restrictions, and routing semantics. Do not introduce connectivity through indiscriminate snapping or endpoint merging.

## 3. Method selection
Distinguish exact duplicate records, equal geometry with different legitimate attributes, shared segments, fragmentation and invalid geometry. Compare raw versus cleaned length counts under narrowly justified transformations. Where gaps or intersections cannot be resolved from source metadata, flag an uncertain network rather than invent topology.

## 4. Tools and resources
GeoPandas/Shapely validation, equals/overlay/linemerge, STRtree or a spatial index; NetworkX/OSMnx for a graph only after verified topology. Preserve raw identifier, feature properties, and change log.

## 5. Domain safeguards
Be cautious with `buffer(0)` and repair functions: they can change geometry and are not a generic fix for road lines. Never snap road crossings together just because projected coordinates intersect. Clipping lines at a boundary can create artificial terminal nodes.

## 6. Adaptive verification and interpretation
Check null/empty/invalid geometries, shared coordinates, duplicated length and unexplained increases/decreases after repair. If a connectivity claim is desired, assess grade separation and disconnected components against source evidence before publishing.

## Research provenance
- Peer-reviewed: [Boeing (2025), street network topology](https://doi.org/10.1111/gean.70009)
- Peer-reviewed: [Haklay (2010), road geometry quality](https://doi.org/10.1068/b35097)
- GitHub implementation: [OSMnx network models and topology guidance](https://github.com/gboeing/osmnx)
- GIS Stack Exchange practice discussion (non-authoritative): [Invalid shapes and nontrivial repair consequences](https://gis.stackexchange.com/questions/311209/how-to-fix-invalid-polygon-with-self-intersection-python)

These references support general concepts and implementation choices. Community examples are not scientific validation. The skill must remain useful offline: do not require external calls during question solving.
