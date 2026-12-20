Prepared the GIS-ready dataset and supporting documentation:

- [az_hospitals.gpkg](sandbox:/tmp/gis_run_6bq26e65/workspace/az_hospitals.gpkg) — EPSG:4326 layers: `hospitals` (144 Arizona points) and `az_counties` (15 county polygons with summaries).
- [import_checks.csv](sandbox:/tmp/gis_run_6bq26e65/workspace/import_checks.csv) — import counts and data-quality checks.
- [methods.md](sandbox:/tmp/gis_run_6bq26e65/workspace/methods.md) — processing methods, layer details, and limitations.

The source table included multiple states; non-Arizona rows were excluded. Two Arizona points fall outside their reported county polygons and are flagged, not repositioned. The source `name` field is `"Arizona"` for every Arizona record, so it is not a usable facility name.