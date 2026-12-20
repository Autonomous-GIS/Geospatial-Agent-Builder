# NYC Parks & Brooklyn Schools Explorer

## Open locally
1. Keep `index.html`, `parks.geojson`, `schools.geojson`, and `neighborhoods.geojson` together.
2. From this directory run `python -m http.server 8000`.
3. Open `http://localhost:8000/`. The app loads the supplied data from local files. Leaflet and OpenStreetMap tiles are external (internet required); data records are not sent to a web GIS service.

Controls: **All supplied extent** and **Brooklyn** adjust the view; choose one of 69 Brooklyn Neighborhood Tabulation Areas from the selector or click its polygon; search parks/schools; narrow parks by borough and type; toggle layers. Selecting a search result zooms to the feature and opens its source-attribute popup. The search result pane shows at most 40 matching items; the map layers and totals use all eligible records.

## Data and validation
The supplied GeoPackages were read as EPSG:4326 and converted without reprojection, geometry simplification, filtering, or dropping source attribute fields. GeoJSON is packaged locally. QA compared source and output record counts, all source property keys and values, and topological geometry equality, and checked geometry validity/empties and extents. See `qa_report.json`. Results: 2,061 NYC park-property polygons, 600 Brooklyn school points, and 69 Brooklyn neighborhood polygons; every geometry is valid and non-empty. All 2,061 parks, 600 schools, and 69 neighborhoods are available in the map layers.

## Interpretation and limits
“Park property” is the supplied NYC Parks property/acquisition footprint dataset, not an independently verified inventory of publicly accessible parks. The app explicitly carries the supplied `park_data_semantics` warning into the detail popup. School locations and other attributes are displayed as supplied, not independently verified. Neighborhood data are Brooklyn NTA polygons. Map background uses OpenStreetMap and therefore requires connectivity; if the basemap is unavailable, the local feature layers still load. The map is interactive but this build has not undergone automated browser, screen-reader, or real-device performance testing.
