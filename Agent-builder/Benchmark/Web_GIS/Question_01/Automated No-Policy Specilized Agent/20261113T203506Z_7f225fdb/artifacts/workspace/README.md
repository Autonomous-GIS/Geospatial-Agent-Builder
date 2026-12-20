# Brooklyn Places — local geographic explorer

A static browser map for exploring park properties and public-school locations in the supplied Brooklyn datasets. Includes name/attribute search, park-type filter, layer visibility, optional neighborhood boundaries, clickable map features and feature detail cards.

## Run locally

Keep `index.html`, `parks.geojson`, `schools.geojson`, and `neighborhoods.geojson` in the same folder. From that folder run:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000>. Do not open the HTML directly as `file://`: browsers commonly block local GeoJSON fetches.

The app and GeoJSON are local. The current version loads Leaflet from unpkg and OpenStreetMap tiles over the internet; an internet connection is needed for those. The map can still display vector data without tile access (a blank background may appear). Use an approved tile provider/hosting arrangement if deploying publicly; observe tile-provider policies.

## Included data & interpretation

- **Parks:** 628 records selected from `park_property_footprints_nyc.gpkg` where borough code is `B`. Polygon footprints with available name, type/subtype, reported acreage, address/location, jurisdiction, waterfront flag, ZIP and acquisition date. The source dataset covers NYC; this app filters to Brooklyn. These are park-property records, not confirmation of public access, facilities, hours, present condition, or legal access.
- **Schools:** all 600 points in `schools_brooklyn.gpkg`; available name, ATS/building/location identifiers and district number. School operating status, grade levels and programs are not represented.
- **Neighborhood context:** 69 polygons from `nta_brooklyn.gpkg` (2020 NTA attributes).

The source GeoPackages declare EPSG:4326; exported GeoJSON uses standard longitude, latitude coordinate order. Park and neighborhood polygons have been simplified slightly for display performance only; no spatial analysis is performed, and simplification is not suitable for measurements or authoritative boundary use. Counts are dataset feature counts, not a census of currently accessible facilities. Source publication dates and full upstream provenance were not available in the supplied files; verify with the relevant NYC agency for consequential use.

## Validation / limitations

Data exports preserve the input geometry CRS, names/attributes are presented from the supplied data, and the park filter is based on borough code `B`. This deliverable has not been browser-tested in this execution environment. Before relying on it, open in current desktop/mobile browsers, test searches and feature details, and verify the data snapshot and intended accessibility with source agencies.
