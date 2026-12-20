## Explorer

- [Download the complete explorer bundle](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_05/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/brooklyn_park_school_explorer.zip)
- [Evaluation report](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_05/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/evaluation_report.json) · [README and run instructions](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Web_GIS/Question_05/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/README_explorer.md)

Unzip the bundle, run `python -m http.server 8000 --bind 127.0.0.1` in its directory, then open `http://127.0.0.1:8000/`. The explorer has no external library or basemap dependency.

## Evaluation

The supplied layers contain **2,061 NYC park-property footprints, 600 Brooklyn school points, and 69 Brooklyn neighborhood polygons**. The converted GeoJSON was read back and checked against the supplied layers: feature counts, fields, attribute values, and geometries matched; geometries remained exactly equal in EPSG:4326. Identifiers were unique, and the school coordinate attributes matched their point geometries.

I exercised the app script with a mocked DOM/canvas, checking full-data loading, search, record selection/details, and neighborhood filters against the spatial membership indexes for **all 69 NTAs**. Example views: Greenpoint shows **14 park records and 5 school points**; Williamsburg shows **32 and 11**. Green-Wood Cemetery returns zero of each under the stated rules. Park counts use footprint–NTA intersection; school counts use point-within-NTA. Boundary-crossing park records may appear in more than one neighborhood view.

This is code-path and data-integrity evidence, **not** a live-browser usability or speed test. Real browser rendering/performance, responsive visual review, and assistive-technology testing remain unverified. The supplied park layer represents property/acquisition records and does not certify public access. Its metadata dates and the NTA metadata dates are layer-record timestamps, not a common observation period; the supplied school layer has no date field.
