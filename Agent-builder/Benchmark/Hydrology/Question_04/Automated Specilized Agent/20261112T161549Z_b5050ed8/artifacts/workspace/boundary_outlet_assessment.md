# Outlet / reference-boundary assessment

## Finding

Neither supplied product, used as a single polygon or as an unqualified 51-feature collection, is an exact watershed boundary for the supplied station point. Both contain the same HUC topology, so either can provide a **coarse HUC12-based approximation** by dissolving the recursively upstream HUC12 units. That aggregate includes the entire HUC12 containing the station, however, whereas the station lies inside that unit; it is therefore not station-point exact. Product A has cleaner lower-level polygon topology in this comparison (no areal overlap excess among the 47 HUC12 features), but the supplied metadata do not establish A as newer or more authoritative. Do not choose A solely as an authoritative WBD version.

## Evidence

- Outlet file: site `01576500`, point at (-76.277181, 40.050097), stated reference “USGS NWIS reported station coordinates.”
- Both products have 51 matching `objectid`s and identical nongeometry attributes. The records state WBD, NRCS/USGS as source/originator; `loaddate` values are the same in A and B (Aug 15 and Aug 16, 2024 UTC by feature level). All 51 geometries differ, so the files are not byte-for-byte duplicates and internal metadata do not resolve which geometry is current.
- The point lies in HUC8 `02050306` (“Lower Susquehanna”; feature 297) and HUC12 `020503061107` (“Lower Conestoga River”; feature 20338). The point is about 24.6 km inside the HUC8 perimeter and 2.45–2.46 km inside the HUC12 perimeter; neither individual polygon has an outlet boundary at the station.
- HUC8 geometry area is 6,436.81 km² (A) / 6,437.59 km² (B); the HUC12 geometry area is 142.59 / 143.81 km². Stored area fields are identical between products (6,439.24 and 142.66 km² respectively). These are different reporting-unit scales, not alternative station delineations.
- Following the HUC12 `tohuc` links upstream from `020503061107` selects 12 upstream HUC12s plus the containing unit (13 total). Their stored areas sum to 1,230.41 km². Dissolved geometry is 1,229.76 km² in A and 1,225.50 km² in B (the two dissolved footprints have 18.81 km² symmetric difference and 0.985 IoU). This is a defensible **unit-network aggregate** for the HUC12 outlet, but it retains the whole target unit; the unknown part downstream of the station is not clipped.
- Feature-by-feature A/B geometry comparison in EPSG:26918: median IoU 0.960; median boundary Hausdorff distance 290 m. For feature 20338, symmetric difference is 6.21 km², IoU 0.958, maximum boundary separation about 300 m. For feature 297, symmetric difference is 35.16 km², IoU 0.995. The summed 306.06 km² across all feature differences is not a unique footprint because the products include nested hierarchy levels.
- A has no detectable areal overlap among its 47 HUC12 polygons; B has 16.48 km² overlap excess across those records (3.94 km² in the 13-unit upstream aggregate). This favors A for a clean dissolve/topology workflow, but is not independent evidence of which boundary is more accurate.

## Terrain check and limits

The supplied DEM is EPSG:26918, approximately 10 m cells, 5,358 × 4,849, with no NoData value declared and no source/date in its tags. GRASS SFD delineation at the exact point captures only 162 cells (0.016 km²), showing that the point is not represented on the derived flow path. A nearby high-|accumulation| cell selected for a diagnostic snap is about 129 m away; snapping there yields 604.02 km², but that candidate basin reaches the DEM's north and east edges and is not independently validated. The large difference between the exact-point result and this alternative is outlet-placement sensitivity, not a validated drainage-area estimate. It is explicitly a screening diagnostic, not an outlet area or validation of A/B.

A live NWIS site-record request could not be reached in this runtime; no independently retrieved station drainage area or authoritative station basin was available. A full point-specific result requires a verified channel/outlet snap and a larger, appropriately conditioned DEM (or authoritative station basin), plus inspection of culverts/bridges and independent hydrography.

## Artifacts

- `boundary_product_comparison.csv`: per-feature areas, symmetric differences, IoU, and boundary distances.
- `boundary_difference_zones.gpkg`: polygonal A/B geometry differences by feature.
- `outlet_upstream_huc12_members.csv`: the 13 HUC12 units selected by recursive `tohuc` tracing.
- `upstream_HUC12_union_A.gpkg` / `upstream_HUC12_union_B.gpkg`: dissolved unit-network approximations; each explicitly includes the entire target HUC12.
- `dem_sfd_snapped_screening.gpkg`: edge-truncated, snapped DEM screening basin only.
