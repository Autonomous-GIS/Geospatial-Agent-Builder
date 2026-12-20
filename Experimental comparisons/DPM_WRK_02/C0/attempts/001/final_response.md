Created the requested inventory and a reproducible build script:

- [maricopa_roads_by_tract.gpkg](sandbox:/tmp/gis_run_x1sm6_p_/workspace/maricopa_roads_by_tract.gpkg) — `road_segments` and `tract_inventory` layers, in EPSG:26912.
- [tract_road_inventory.csv](sandbox:/tmp/gis_run_x1sm6_p_/workspace/tract_road_inventory.csv) — one row for each of 1,009 tracts, with total and MTFCC-specific feature counts and lengths.
- [preparation_notes.md](sandbox:/tmp/gis_run_x1sm6_p_/workspace/preparation_notes.md) — method, assumptions, checks, and interpretation notes.
- [build_maricopa_roads_by_tract.py](sandbox:/tmp/gis_run_x1sm6_p_/workspace/build_maricopa_roads_by_tract.py) — rerunnable build script.

The GeoPackage contains 135,058 clipped road/tract features. The summed tract-level length is 34,948.258 miles; it is a tract sum, not unique county mileage, as roads on shared tract boundaries may be represented in both tracts.