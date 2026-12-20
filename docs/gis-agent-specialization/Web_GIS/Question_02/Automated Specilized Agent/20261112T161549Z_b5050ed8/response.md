**Brooklyn park-and-school explorer**

- [Download/open the explorer](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_02/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/brooklyn_park_school_explorer.html)
- [Local setup and data notes](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_02/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/README_brooklyn_park_school_explorer.md)

It includes a Brooklyn-wide neighborhood-count view and neighborhood detail views with searchable park-property and school records. The data is embedded in the HTML; Leaflet and the basemap load from public services, so an internet connection is needed. To run locally, serve the folder with `python -m http.server 8000` and open the HTML file in a browser.

The embedded data and neighborhood totals were checked: 628 park-property records and 600 school-location records across 69 neighborhoods. **Important limitation:** the park source says public accessibility is not certified, so property records should not be interpreted as proof of public access. Browser rendering and assistive-technology testing could not be completed in this environment.
