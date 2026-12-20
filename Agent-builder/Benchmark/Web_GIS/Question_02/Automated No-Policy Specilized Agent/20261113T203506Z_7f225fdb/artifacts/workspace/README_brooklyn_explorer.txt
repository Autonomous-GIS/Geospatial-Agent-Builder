# Brooklyn Parks & Schools Explorer

Open `brooklyn_parks_schools_explorer.html` in a modern browser. It is a standalone HTML application with the feature data embedded. A network connection is needed to load Leaflet and OpenStreetMap basemap tiles; data overlays and controls depend on those external resources for full rendering.

## What it includes
- Brooklyn-wide map plus a selector/zoom for each of the 69 supplied 2020 Brooklyn Neighborhood Tabulation Areas.
- Toggleable park-property polygons, school-location points, and neighborhood outlines; search by park or school name.
- Citywide totals: 628 Brooklyn park-property records and 600 school-location records. Neighborhood counts are assigned once per park by a point-on-surface within an NTA (619 assigned; 9 remain only in Brooklyn-wide results) and school point-in-polygon (600 assigned).

## Important interpretation limits
- Study area is Brooklyn, not all five NYC boroughs. Brooklyn boundaries and neighborhood areas come from the supplied input.
- A park-property polygon indicates a property record, not verified public access, amenities, operational status, or park experience; acres are source attributes.
- A school point is a location record, not necessarily a unique campus. Counts are not measures of access or quality.
- Park and NTA files contain metadata timestamps (2026-10-16 and 2026-11-02); the school file has no date fields. These do not establish the underlying source publication date or refresh cadence. Confirm freshness with data owners before operational or policy use.
- The map simplifies polygon boundaries slightly for browser drawing; source files are unchanged.

## Inputs
`park_property_footprints_nyc.gpkg`, `nta_brooklyn.gpkg`, and `schools_brooklyn.gpkg` were read from the project data directory. They are in EPSG:4326. Parks were limited to borough code `B`; schools and NTAs are Brooklyn-specific.
