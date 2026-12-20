Completed the tract-level mapped-road inventory. The files are in Workspace:

- `maricopa_roads_by_tract.gpkg` — `roads_by_tract` and `tracts` layers, both in EPSG:26912.
- `tract_road_inventory.csv` — one row per tract, including road-feature counts and length totals by source MTFCC category. Import `GEOID` as text to retain its leading zero.
- `preparation_notes.md` — method, QA results, provenance, and limitations.
- `prepare_maricopa_roads.py` — rebuild script for the GeoPackage and CSV.

The inventory has **135,178** positive-length road-feature/tract records across **1,009** tracts. Summed tract-assigned mapped length is **56,360.916 km**. The saved outputs were reopened and checked; counts and lengths reconcile, and a script rerun reproduced the CSV and length total.

This is a tract allocation of mapped linework, not deduplicated county road mileage. Coincident source features are retained, and shared-boundary linework may be counted in both tracts. Input vintage and positional accuracy were unavailable; the results do not establish routing connectivity.
