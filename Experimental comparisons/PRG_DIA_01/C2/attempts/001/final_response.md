Implemented and validated the tiled road-inventory workflow. The requested deliverables are:

- [tiled_roads.py](sandbox:/tmp/gis_run_q1fr9thp/workspace/tiled_roads.py)
- [tiling_comparison.csv](sandbox:/tmp/gis_run_q1fr9thp/workspace/tiling_comparison.csv)
- [diagnostics.md](sandbox:/tmp/gis_run_q1fr9thp/workspace/diagnostics.md)

The script also writes a supplemental [road_inventory_by_tile.csv](sandbox:/tmp/gis_run_q1fr9thp/workspace/road_inventory_by_tile.csv) containing the full tile/category inventory.

The run processed 124,908 Maricopa-coded source records in 55 tiles. Tiled and untiled direct results matched on source IDs and on grouped counts and lengths across the full population; the five-tile reference comparison has 47 rows and zero mismatches. The inventory totals 124,816 positive-length clipped source segments. Its summed length is a **source-segment total**, not dissolved or unique physical road mileage.

Tile assignment uses each county-clipped segment’s `point_on_surface`; lines are not split or apportioned among cells they cross. Lengths are planar measurements in EPSG:26912. The diagnostics describe the scope, checks and limitations.
