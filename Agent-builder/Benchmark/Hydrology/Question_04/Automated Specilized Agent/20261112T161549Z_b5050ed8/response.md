## Decision

**Neither product, used as supplied or as a single outlet-containing polygon, is an exact watershed boundary for station 01576500.** Both contain the same HUC12 network and can support a **coarse upstream-unit approximation** when the linked units are aggregated. That aggregation includes the entire unit containing the station, so it is not clipped to the actual outlet point.

For a preliminary HUC12 aggregation, **A is the cleaner geometry**: its lower-level polygons have no detected areal overlap, while B has overlap excess. That is a topology advantage—not evidence that A is newer or more accurate. The supplied metadata do not identify a preferred authoritative version.

## Product differences and outlet fit

The products have the same 51 feature IDs and identical nongeometry attributes, including their WBD/NRCS–USGS source labels and feature load dates. **All 51 geometries differ.** In EPSG:26918, the median feature IoU is 0.960 and the median boundary Hausdorff distance is about 290 m.

The outlet point lies in both:

- **HUC12 `020503061107`, Lower Conestoga River** (feature 20338): geometry area is 142.59 km² in A and 143.81 km² in B. Its A/B symmetric difference is 6.21 km², with IoU 0.958. The station is about 2.45 km inside this unit’s perimeter.
- **HUC8 `02050306`, Lower Susquehanna** (feature 297): geometry area is about 6,437 km². Its A/B symmetric difference is 35.16 km², with IoU 0.995. The station is about 24.6 km inside its perimeter.

These are nested hydrologic units at different scales, not alternative station-specific delineations. Following the supplied `tohuc` links upstream from the station’s HUC12 selects **12 upstream HUC12s plus the containing unit**. Their stored areas sum to 1,230.41 km²; dissolved geometry is 1,229.76 km² in A and 1,225.50 km² in B. This is a useful unit-network approximation, but it includes the whole station-containing HUC12 rather than the portion draining to the station. The dissolved A/B footprints differ by 18.81 km² (IoU 0.985).

A has no detected areal overlap among its 47 HUC12 polygons. B has 16.48 km² of overlap excess among those features, including 3.94 km² in the selected 13-unit aggregate. This supports A as the cleaner input for a preliminary dissolve; it does not establish that A is the more current or accurate boundary set.

## Terrain check and limits

The supplied DEM is approximately 10 m, EPSG:26918, and has no source/date in its tags. A GRASS D8 delineation at the exact outlet coordinate returned only 162 cells (about 0.016 km²), indicating that the point is not represented on the derived flow path. A diagnostic snap to a nearby high-accumulation cell about 129 m away produced 604.02 km², but that basin reaches the DEM’s north and east edges. With no independent hydrography or documented stream/culvert conditioning, this is a **screening result, not a verified drainage area**.

I could not retrieve an independent NWIS drainage-area value in this runtime. Therefore, the exact station-point basin remains unresolved; neither product is validated as its exact boundary.

## Artifacts

- `Workspace/boundary_outlet_assessment.md` — detailed assessment
- `Workspace/boundary_product_comparison.csv` and `Workspace/boundary_difference_zones.gpkg` — feature-level geometry differences
- `Workspace/outlet_upstream_huc12_members.csv` — units selected by `tohuc` tracing
- `Workspace/upstream_HUC12_union_A.gpkg` and `Workspace/upstream_HUC12_union_B.gpkg` — coarse aggregates, each including the entire target unit
- `Workspace/dem_sfd_snapped_screening.gpkg` — edge-truncated DEM screening result, not a verified basin
