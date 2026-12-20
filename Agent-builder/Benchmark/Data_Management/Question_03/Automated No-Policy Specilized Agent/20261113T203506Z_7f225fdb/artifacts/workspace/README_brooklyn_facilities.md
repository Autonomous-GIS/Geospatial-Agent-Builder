# Brooklyn Facilities — analysis-ready working dataset

## Deliverables
- `brooklyn_facilities_analysis.gpkg`: `facilities` point layer and `nta_2020` supplied neighborhood boundary layer, both EPSG:2263.
- `data_dictionary.csv`: field names, storage types, and source/derived-field notes.
- `qa_report.json`: row counts, integrity checks, geometry/overlay findings, source hashes.
- `metadata.json`: provenance, processing, CRS, limitations, and license status.

## Contents and preparation
All 10,030 source facility rows are retained. The CSV `geometry` WKT field was parsed into Point geometry; the original text is retained as `source_wkt`. 148 rows have NULL geometry because source WKT is missing. The supplied WKT coordinates are consistent with EPSG:2263 (NAD83 / New York Long Island, US survey foot): transforming every nonzero point to EPSG:4326 agrees with supplied latitude/longitude to less than 1.1e-10 degrees. The two source coordinates are not silently treated as lon/lat geometry.

Raw `latitude`, `longitude`, `nta2020`, and all other source attributes are preserved. Added `latitude_clean` and `longitude_clean` convert zero coordinate sentinels to NULL. Added `geometry_status` reports source geometry availability. `nta2020_spatial` and `nta_match_status` report an independent within-point overlay against the supplied 69-feature NTA layer; they do not overwrite the source neighborhood assignment.

## QA findings
- 10,030 facilities; 10,030 unique `uid` values; no duplicate IDs or fully duplicate rows. All source records report `boro=BROOKLYN` and `borocode=3`.
- 9,882 valid Point geometries; 148 missing. No WKT parse errors.
- Overlay diagnostic: 9,832 source NTA codes agree with the containing supplied polygon; 3 differ; 47 points are not within any supplied polygon; this includes all 38 geometries with missing source `nta2020` (the other 9 outside points have a source code). The separate 148 NULL-geometry features are flagged `no_geometry`.
- No automatic repairs, record deletions, or source-value corrections were made.

## Use cautions
This is a prepared analysis copy, not an authoritative facilities inventory. The source files provide no owner/provider, release date, license, field specification, or accuracy statement. Confirm lineage and redistribution rights with the steward. Review the neighborhood overlay exceptions and investigate records with missing locations before neighborhood-level reporting. Zero capacity values are retained because their meaning is unspecified.
