Completed the tract-level mapped-road inventory.

- [maricopa_roads_by_tract.gpkg](sandbox:/tmp/gis_run_pvuzvt7i/workspace/maricopa_roads_by_tract.gpkg) — layer `roads_by_tract`, 132,261 features in EPSG:26912.
- [tract_road_inventory.csv](sandbox:/tmp/gis_run_pvuzvt7i/workspace/tract_road_inventory.csv) — 1,009 tract records; GEOIDs retain their leading zero.
- [preparation_notes.md](sandbox:/tmp/gis_run_pvuzvt7i/workspace/preparation_notes.md) — inputs, method, assumptions, and validation details.

The inventory totals about **51.78 million meters** of mapped road geometry. Shared boundary linework is assigned once, to the intersecting tract with the lowest GEOID. The GeoPackage was reopened and checked for feature count, CRS, geometry validity, and length consistency.