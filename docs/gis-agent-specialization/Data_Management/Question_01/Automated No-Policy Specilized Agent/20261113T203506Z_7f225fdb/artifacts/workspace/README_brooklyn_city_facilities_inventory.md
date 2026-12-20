# Brooklyn City Facilities Inventory

**Primary data:** [`brooklyn_city_facilities_inventory.gpkg`](brooklyn_city_facilities_inventory.gpkg), layer `brooklyn_facilities`  
**Metadata and field dictionary:** [`brooklyn_city_facilities_inventory_metadata.json`](brooklyn_city_facilities_inventory_metadata.json)

## Source choice and scope
Selected `facilities_brooklyn.csv` (10,030 records): it is a broad, multi-service facility inventory. The supplied `schools_brooklyn.gpkg` contains 600 school points only, so it is a useful thematic supplement but not a substitute; it was not merged because the entity scope/schema differ and overlap is possible. The selected source includes operator types `Public`, `Non-public`, and blank. It should be interpreted as a broad public-services-related facilities inventory, **not** as a verified list of only publicly owned or publicly accessible places.

## Preparation and checks
All 10,030 rows and their source attributes were retained. `uid` is non-null and unique in this snapshot. The source WKT points are projected coordinates; EPSG:2263 was inferred and checked against the explicitly named source latitude/longitude for all 9,882 located records (maximum absolute mismatch < 1e-8 degrees), then transformed to EPSG:4326. Canonical `latitude`/`longitude` and map geometry come from the transformed points. The 148 records whose source coordinates are `(0,0)` and whose WKT is null are retained with null geometry and `geometry_status=missing_source_coordinates`; original fields remain available for audit. No rows were deduplicated or categories recoded.

## Important limitations
The supplied files do not state source date/version, license, provider contact, update cadence, full field definitions, or positional accuracy. Confirm these before authoritative reuse or redistribution. `optype` is incomplete (2,678 blank) and does not prove ownership/access. Repeated facility-name/address pairs were not assumed duplicates. `capacity` semantics and zero values are not established.
