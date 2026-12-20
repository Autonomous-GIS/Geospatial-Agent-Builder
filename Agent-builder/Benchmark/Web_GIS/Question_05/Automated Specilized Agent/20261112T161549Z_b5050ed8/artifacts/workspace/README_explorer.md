# Brooklyn Parks & Public Schools Explorer

A self-contained local Web GIS viewer for the supplied GeoPackages. It has no tile, map-library, or other external network dependency. The app loads the full prepared GeoJSON layers in the browser, draws them on a responsive canvas, and lets users pan/zoom, toggle layers, search records, inspect every supplied attribute, and select a Brooklyn neighborhood.

## Run locally

Keep `index.html` and all `.geojson` / membership `.json` files together. From this directory run:

```bash
python -m http.server 8000 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8000/>. A local HTTP server is needed because browsers restrict `fetch()` from `file://` URLs. No internet connection is needed. The supplied GeoPackages are not modified.

## Included layers and representation

- `parks.geojson`: 2,061 NYC Parks property/acquisition footprint records (37 source properties each), all 5 boroughs; EPSG:4326 MultiPolygons.
- `schools.geojson`: 600 supplied Brooklyn school point records (7 source properties each); EPSG:4326 Points.
- `neighborhoods.geojson`: 69 Brooklyn 2020 NTA polygons (15 source properties each); EPSG:4326 MultiPolygons.
- `park_nta_membership.json`: neighborhood -> source park `:id` list; spatial association is footprint `intersects` NTA.
- `school_nta_membership.json`: neighborhood -> school `ATS` list; assignment is point `within` NTA.
- `nta_label_points.json`: representative-point label locations, only for cartographic labeling.

The park layer carries `:created_at`/`:updated_at` metadata of 2026-10-16 (UTC) on the supplied records and `acquisitiondate` values; the NTA layer carries `:created_at`/`:updated_at` 2026-11-02 (UTC); the school layer has no date field. These are supplied record metadata, not a shared observation period. Park acquisition dates are carried through as source attributes, not interpreted as the observation period. The GeoJSON conversion retains each source feature, all source attribute names and values, and the exact source geometry coordinates (validated against the source geometries). Source date-time values are serialized as ISO strings and missing attributes as JSON `null`. JSON is longitude/latitude order. The canvas projects the supplied EPSG:4326 coordinates to Web Mercator for display only.

## How to read the map

The “All supplied data” view shows the full extent of the NYC park layer, alongside all Brooklyn school points and all Brooklyn NTA outlines. Selecting an NTA filters park records by **intersection** and schools by **point within**. The full source park geometry is still drawn, rather than clipped to the neighborhood; a footprint crossing an NTA boundary can therefore appear in more than one neighborhood view and contribute to more than one selected-view count. This is a record explorer, not an areal summary or unique-site count across neighborhoods.

A park-property/acquisition record is not proof of public access. The school points are records, not enrollment/population or capacity. Zero matches indicate no associated source record under the stated predicate; they do not imply missing/unknown data. Park addresses are null for 824 of 2,061 source records and acquisition dates are null for 92; this incompleteness is preserved. No distances or areas are calculated. This offline app uses the supplied neighborhood boundaries for geographic context, not streets or imagery.

## Evaluation

See `evaluation_report.json` for the validation detail. In brief, all 2,730 source features were read back from the published GeoJSON with matching counts, fields and values; geometries were exactly equal in EPSG:4326; identifiers were unique; and all geometries were valid. The generated neighborhood indexes contain 688 park/NTA intersection pairs (632 distinct park records intersect Brooklyn) and 600 school/NTA within assignments. Greenpoint resolves to 14 park records and 5 school points; Williamsburg to 32 and 11. The full dataset is about 9.7 MB of GeoJSON plus small membership indexes, with all geometries rendered client-side and no generalization or clipping.

The current JavaScript was executed with a mocked DOM/canvas harness: the app loaded all layers and exercised full-data counts, Greenpoint and Williamsburg filters, search, and record selection/details. JavaScript syntax and local HTTP delivery of every required file were also checked. This mock does not prove real-browser rendering or speed. A live browser session, screen-reader workflow, assistive technology and user testing were not available; visual/operational performance and accessibility therefore remain unverified. The layout includes responsive stacking, keyboard zoom/pan, native form controls, focus indicators, and a selectable record list, but those are not a conformance claim.
