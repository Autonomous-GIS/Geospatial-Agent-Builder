# Pima County hospital-distance consistency

## Finding

For all 270 Pima County census tracts, the nearest hospital IDs were identical using UTM Zone 12N planar distance and WGS84 ellipsoidal geodesic distance (270/270; Spearman rank correlation of distances = 1.000). The UTM distances were slightly shorter: median absolute difference 1.7 m, 95th percentile 7.7 m, and maximum 17.6 m (0.04% of the corresponding geodesic distance). Thus the two methods are highly consistent for these straight-line distances; UTM is suitable for kilometre-scale reporting here, while geodesic values avoid projection distortion. No decision threshold was supplied, so this is a consistency assessment, not a threshold pass/fail judgment.

## Method and checks

Each tract is represented by its Census `INTPTLON`/`INTPTLAT` internal point (not its centroid or boundary). Facility locations are CSV longitude/latitude points whose recorded status is exactly `OPEN`. The geodesic search used all 1,604 valid OPEN records in the supplied nationwide inventory. For planar comparison, only the 153 facilities within 500 km geodesically of at least one tract point were projected; this avoids applying one local UTM CRS to a nationwide inventory. All geodesic winners were in this regional set, and the farthest tract’s geodesic nearest hospital was 107.846 km away. Coordinates were transformed from EPSG:4326 to EPSG:32612; planar units are metres, converted to kilometres. Geodesics use WGS84 and `pyproj.Geod.inv`. Ties within 1 mm are retained as sorted ID lists; none occurred.

All 270 GEOIDs were unique, tract geometries were valid, and all internal points were covered by their tract polygons. No OPEN hospital had invalid coordinates. The script also checks a known WGS84 1° baseline, distance symmetry, finite/nonnegative outputs, CRS units, and candidate coverage. Results round distances to 1 m; displayed precision is not positional accuracy.

## Limits

These are point-to-point geometric distances, not routes, travel times, population-weighted access, or proof that a listed facility is currently operating. The hospital CSV has no as-of/date field. The GeoPackage `last_change` value (2026-10-09T16:59:30.936Z) is container metadata, not a hospital-status date; no positional-accuracy specification is supplied. Census internal points are tract proxies, not household or hospital-entrance locations. The supplied hospital inventory, rather than an independently verified current registry, defines the facility population.
