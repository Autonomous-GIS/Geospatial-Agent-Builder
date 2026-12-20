# Brooklyn parks + schools explorer

## Run locally

1. Keep `brooklyn_park_school_explorer.html` as a standalone file.
2. Serve this folder over HTTP (recommended): `python -m http.server 8000`
3. Open `http://localhost:8000/brooklyn_park_school_explorer.html`.

The feature data is embedded in the HTML. Leaflet and the CARTO/OpenStreetMap basemap are loaded from public services, so an internet connection is required for the map. No credentials are needed.

## What it shows

- Brooklyn-wide overview: 69 Brooklyn 2020 Neighborhood Tabulation Areas shaded by source-record counts; switch between park-property records and school location records. Select a neighborhood from the map, rank list, or dropdown.
- Neighborhood view: detailed park-property polygon records and school point records, independently switchable; search and an accessible feature list support locating records without map clicking.
- Park features are clipped at the assigned neighborhood boundary in this display. This is a cartographic representation only.

## Data and interpretation

Inputs are the provided `park_property_footprints_nyc.gpkg`, `nta_brooklyn.gpkg`, and `schools_brooklyn.gpkg`. Input layers are EPSG:4326. Brooklyn parks were selected by `borough = B`: 628 polygon records, all marked `retired=False`. The source's `park_data_semantics` field says these are NYC Parks property/acquisition records and that public accessibility is not certified. Thus the map does not establish public access, and property-record counts are not unique-park counts. The 600 school points have 600 distinct ATS identifiers.

For assigning each park polygon to one neighborhood, source and NTA geometries were transformed to EPSG:2263 (New York Long Island State Plane, feet), and the park was allocated to the NTA with the greatest polygon-intersection area. Each school point was assigned to its containing NTA. Neighborhood metrics are counts of those assigned source records; they are not rates, population-normalized measures, proximity analyses, service areas, or evidence of access/equity.

The GeoPackage table metadata timestamps are 2026-11-12. They may reflect packaging/update time, not the date observations were collected; source-vintage dates and upstream source URLs were not supplied. NTA boundaries and detailed map geometries are lightly simplified for display, park geometries are clipped to their assigned NTA, and source feature counts/attributes are retained. GeoJSON coordinates remain WGS84 longitude/latitude; Leaflet displays them over a Web Mercator tile basemap.

## Validation performed

- Checked source CRSs, geometry types/extents, feature counts, and geometry validity.
- Confirmed 628 Brooklyn park records, 600 school points with unique ATS values, and 69 unique neighborhood polygons.
- Verified every park is assigned once and every school point is assigned once; neighborhood park counts sum to 628 and school counts sum to 600.
- Checked generated feature collections and coordinate ranges and confirmed embedded JSON parses.

This is a static local explorer, not an authoritative service or a substitute for current agency records. Basemap/service availability, accessibility with assistive technology, and performance across target devices have not been user-tested.
