# Brooklyn schools & neighborhoods — local map and read-only service

## Run

Requires Python 3 (no Python package installation). From this directory:

```sh
python3 server.py
```

Open **http://127.0.0.1:8000/**. Use `Ctrl+C` to stop. The server binds to loopback by default and exposes GET-only data endpoints. Do not change the bind address to a public interface without adding appropriate production security and operations controls.

The interactive UI uses Leaflet 1.9.4 and OpenStreetMap tiles from public CDNs/services, so the browser needs internet access for those assets and the street basemap. The local data endpoints remain served by this application. If external access is unavailable, the map may lack its library/base tiles; the GeoJSON API still works.

## Read-only endpoints

- `GET /api/neighborhoods.geojson` — 69 MultiPolygon features in GeoJSON, WGS 84 longitude/latitude. Useful properties: `nta_code`, `neighborhood`, `abbreviation`, `community_district`, `district_name`, `school_count`.
- `GET /api/schools.geojson` — 600 Point features. Useful properties: school name, ATS/building/location codes, geographic district, coordinates, and point-in-polygon neighborhood code/name.
- `GET /api/coverage.json` — counts, WGS 84 extents, source file/layer information, and coverage caveat.
- Short forms `/api/neighborhoods`, `/api/schools`, `/api/coverage` are also available.

Non-GET mutation methods are rejected (405). This is a small local read-only file service, not an authenticated or hardened Internet-facing production API.

## Scope and interpretation

Built from supplied `nta_brooklyn.gpkg` (`nta_brooklyn`) and `schools_brooklyn.gpkg` (`schools_brooklyn`); supplied `facilities_brooklyn.csv` was not used because the request specified neighborhoods and public schools. The source datasets were read in EPSG:4326; GeoJSON coordinates are longitude, latitude. The 600 supplied school points spatially fall within one of the 69 supplied neighborhood polygons; each point was assigned using `within`. This is a location association, not an attendance zone. The files provide no basis to claim the school set is a complete/current inventory. Neighborhood source record timestamps are 2026-11-02; this is not necessarily the date represented by the data. School source attributes do not provide an observation/update date.

## Files

- `index.html` — responsive interactive map
- `server.py` — local GET-only HTTP server
- `data/*.geojson`, `data/coverage.json` — map and API data products generated from supplied GeoPackages
