Created the local map and read-only service.

**Download:** [Brooklyn map package ZIP](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_03/Automated%20No-Policy%20Specilized%20Agent/20261113T203506Z_7f225fdb/artifacts/workspace/brooklyn_school_map.zip)  
The unpacked project is in `Workspace/brooklyn_school_map/`.

Run it with:

```sh
cd brooklyn_school_map
python3 server.py
```

Then open **http://127.0.0.1:8000/**. The map has searchable neighborhood and school features, popups, layer toggles, and a coverage summary.

The service provides `GET /api/neighborhoods.geojson`, `GET /api/schools.geojson`, and `GET /api/coverage.json`. It serves **69 neighborhood polygons** and **600 school points**; all supplied geometries passed validity checks, and all 600 school points fall within a supplied neighborhood polygon. Non-GET mutation requests are rejected.

The coverage display describes only the supplied files—it does not establish that the school inventory is complete or current. Leaflet and the optional OpenStreetMap basemap use external services, so the browser needs internet access for those assets; the data service itself runs locally.
