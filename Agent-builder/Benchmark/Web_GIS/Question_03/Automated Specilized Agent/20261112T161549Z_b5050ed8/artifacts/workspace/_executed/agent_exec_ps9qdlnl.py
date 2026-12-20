import pathlib,os
APP=pathlib.Path(os.environ['AGENT_WORKSPACE'])/'brooklyn-webgis'
readme='''# Brooklyn neighborhoods & public schools — local Web GIS

A small local browser map plus a read-only GeoJSON service, built from the two supplied GeoPackages. No Python packages or remote JavaScript libraries are required.

## Run locally

Requires Python 3.8 or newer.

```sh
cd brooklyn-webgis
python3 serve.py
```

Then open **http://127.0.0.1:8000/**. Stop with Ctrl-C. The service binds only to loopback; it is intended for local use, not public deployment. Choose another port with `PORT=8010 python3 serve.py` if needed.

The interactive SVG map, data, and service run locally; there is no external basemap. Drag to pan, use the zoom buttons or mouse wheel, toggle layers, click a polygon or school marker, and search by neighborhood/school name or school ATS code. The feature directory provides keyboard-accessible alternatives to map clicking. Exact-coincident school points are combined only for display; the popup lists each separate source record.

## Geographic data service (GET-only)

All response geometries use GeoJSON longitude, latitude coordinates (WGS 84 / OGC:CRS84 convention; source layers are EPSG:4326). There are no create, update, or delete operations.

- `GET /api` — service description
- `GET /api/collections` — collection summaries and spatial extents
- `GET /api/collections/neighborhoods/items` — 69 neighborhood polygons
- `GET /api/collections/schools/items` — 600 school point records
- Either items URL may take `?bbox=west,south,east,north` in decimal degrees. This selects features whose **bounding boxes** intersect the requested box (not exact geometry intersection). A single non-antimeridian-crossing bbox is supported.
- `HEAD` and `OPTIONS` are also supported. Write methods return HTTP 405.

GeoJSON snapshots are also in `data/`. The `school_record_count` polygon property is a derived count of supplied point records covered by each polygon, using point-in-polygon coverage against the supplied data. It counts records, not unique school sites; it is not a rate or an independent school-site inventory.

## Data, coverage, and limits

Inputs: `nta_brooklyn.gpkg` (layer `nta_brooklyn`) and `schools_brooklyn.gpkg` (layer `schools_brooklyn`), as supplied. We inspected their layer metadata and features; no independent source-authority or completeness check was made.

- **Neighborhoods:** 69 unique NTA2020 polygon features. All have `boroname = Brooklyn`; NTA code/name and community-district fields are retained. The polygon file's feature metadata reports create/update timestamp 2026-11-02; this is not asserted to be the observation date or official update date.
- **Schools:** 600 point records, with 600 unique ATS identifiers and no nulls in the name, ATS, school district, latitude, or longitude fields. The school file does not provide an observed/updated date in the inspected attributes. Source point coordinates match the Latitude/Longitude columns.
- **Coverage check:** all 600 source points are covered by exactly one of the 69 supplied polygons. There are 420 distinct exact coordinate pairs; several school records share a location. This is a check against these files, not proof that the inputs include every Brooklyn school or neighborhood.
- Both inputs report EPSG:4326; output retains their coordinate values and attributes. The display projects coordinates to Web Mercator-style screen positions. No distance/area analysis is presented. Polygon layer geometry validity was checked; no invalid polygon or point geometries were found.
- `school_record_count` is computed from the supplied school points and supplied polygons. It is not a population-normalized measure, does not assert that co-located records are separate physical facilities, and should not be read as an access/equity measure.

The neighborhood file's embedded timestamp is 2026-11-02; the school file has no inspected date. Do not interpret that polygon timestamp as a common snapshot date or evidence of currentness. Coverage statements refer strictly to the supplied files.

## Files

- `index.html` — interactive map and feature directory
- `serve.py` — loopback static server and GET-only GeoJSON API
- `data/neighborhoods.geojson`, `data/schools.geojson` — service collections
- `README.md` — run instructions, API contract, provenance notes, and limitations
'''
(APP/'README.md').write_text(readme)
print('readme created')