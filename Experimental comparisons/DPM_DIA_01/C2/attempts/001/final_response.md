## Deliverables

- [Analysis-ready King County roads GeoPackage](sandbox:/tmp/gis_run_gfzt5eqb/workspace/king_roads_reviewed.gpkg) — layer `king_roads_reviewed`, EPSG:32610.
- [Road attribute audit CSV](sandbox:/tmp/gis_run_gfzt5eqb/workspace/road_attribute_audit.csv)
- [Review notes](sandbox:/tmp/gis_run_gfzt5eqb/workspace/review_notes.md)

## Reliability assessment

The data is **usable for a descriptive, county-bounded coverage inventory, but not verified as a complete or authoritative road inventory**. `LINEARID` is unique across the 66,653 records tagged to King County, and `MTFCC` is populated throughout. However, no source date, attribute specification, or independent road reference was supplied, so attribute correctness, currency, completeness, and positional accuracy could not be established.

`FULLNAME` and `RTTYP` are both null or blank for **23,609 of 66,653** King-tagged records (35.42%). Also, **515** tagged features do not intersect the supplied King County boundary; these were excluded from the clipped output. **334** intersecting features cross the boundary and were clipped. The cause of these boundary discrepancies is unresolved.

The GeoPackage contains **66,138** clipped features. It retains all source MTFCC classes and adds QA flags, class labels, clipped length, and a broad `vehicle_candidate` screen: 65,735 features are candidates and 403 are pedestrian/bicycle-class features. That screen is **not** a verified public-access or drivable-road designation; private, park, service, parking, and trail classes require use-specific review. Exact-geometry duplicate candidates were flagged and retained, not automatically removed.
