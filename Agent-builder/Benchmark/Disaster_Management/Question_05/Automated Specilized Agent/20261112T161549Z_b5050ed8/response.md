## No—the map cannot identify which properties actually flooded during Ida.

The supplied hazard layer describes mapped flood zones; it contains no Ida-specific inundation observations, property identifiers, or damage records. Zone membership therefore does not prove that a property flooded during Ida, and flooding outside the mapped zones remains possible. The layer also lacks an effective-date/version field, so its status for 2021 cannot be verified from the supplied data.

### Geographic assessment

The regional `D02_regional.gpkg` contains **3,066 mapped features across six `DFIRM_ID` values**. The Lancaster County portion (`42071C`) has **210 A, 875 AE, and 971 X** features. The X features are split in the supplied attributes between 0.2%-annual-chance and minimal-hazard subtypes.

I overlaid Lancaster’s mapped A/AE zones with the supplied 2020 census tracts. The A/AE zones cover about **216.2 km²**, with **214.1 km²** within the 116-tract coverage. **104 tracts** have some positive-area overlap; **98** have at least 1% of their area overlapping, and **21** have at least 10%. These figures describe overlap with mapped zones—not flooded properties or residents. The tract population file is not a parcel or building inventory, and the any-overlap count can include small intersections.

For the overlay, I repaired invalid Lancaster hazard geometries, projected both layers to equal-area EPSG:5070, and dissolved the A/AE features before calculating intersections. The tract file covers Lancaster County only, so this is not an assessment of all counties in the regional hazard layer.

To identify properties actually flooded, you would need Ida-specific evidence matched to property or building locations—such as observed inundation or depth data and, ideally, verified inspections or damage observations tied to the event. An event-footprint intersection alone would still be screening evidence, not necessarily proof that a building’s interior flooded.

**Supporting files:** `lancaster_effective_flood_zones_screening.png` (mapped-zone view, not an Ida flood footprint) and `lancaster_tract_effective_A_AE_overlap.csv` (tract overlap results).
