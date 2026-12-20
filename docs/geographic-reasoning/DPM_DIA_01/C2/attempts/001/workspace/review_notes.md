# King County roads: attribute review and analysis-ready preparation

## Decision summary

The supplied road layer is **usable as a descriptive, county-bounded coverage inventory with cautions**, but the attributes do not establish a verified inventory of every real-world road, its current name, public status, or routability. Structural consistency is better supported than thematic correctness or completeness. Use the `vehicle_candidate` field as a transparent first-pass filter only; do not interpret it as a verified public/drivable-road flag.

No independent road reference, source date/version, attribute dictionary, or completeness specification was supplied. Accordingly, this review does **not** measure absolute completeness, positional accuracy, currency, or the truth of road names/classes. The county polygon is used only to select/clip a county extent, not as a road truth source. No geometry was snapped, deduplicated, or repaired.

## Inputs and scope

- `roads_wa.gpkg`, layer `roads`: 374,761 Washington line features, source CRS EPSG:4326, fields `LINEARID`, `FULLNAME`, `RTTYP`, `MTFCC`, `state_code`, `county_geoid`; no data date or schema version was available in the supplied files.
- `counties.geojson`: supplied county reference; selected King County by GEOID `53033` / name `King`, then projected with the roads for processing.
- King selection initially used the source `county_geoid == '53033'`: **66,653** records. `LINEARID` was unique on this selection (66,653/66,653), `state_code` was `WA` throughout, and `county_geoid` was `53033` throughout.
- Analysis CRS/output CRS: **EPSG:32610 (WGS 84 / UTM zone 10N; metres)**, a local projected CRS suitable for county-scale length/clipping. Source coordinates were transformed, not relabelled. County polygon and road geometries were both reprojected before planar clipping/length calculation.
- The boundary-clipped output retains all source MTFCC classes (not just vehicle candidates), uses source tags unchanged, and is not a repaired network.

## Attribute reliability findings

| Field / check | Observed result | Interpretation for inventory |
|---|---:|---|
| `LINEARID` | No null/blank values; unique for all 66,653 county-tagged records | Good within this selected source extract as a record key; does not prove cross-version stability or road-level uniqueness. |
| `FULLNAME` | 23,609/66,653 null or blank (**35.42%**) in county-tagged input; 23,177/66,138 (**35.04%**) in clipped output | A substantial limitation for name-based inventory/search; missing name is not evidence a road is absent or nameless in reality. Completeness of names among non-null records is unverified. |
| `RTTYP` | Same 23,609/66,653 null/blank input records (**35.42%**) and 23,177/66,138 output records (**35.04%**) as `FULLNAME` | Not reliable as a complete route-designation attribute. A missing value may be not-applicable or unpopulated; no supplied data dictionary settles this. Observed non-null codes are retained, not judged against an unavailable versioned specification. |
| `MTFCC` | No missing/blank values; 13 observed code classes; all map to a recognized road/transport feature description used in the output | Useful as a complete source classification field, but no supplied specification or independent check verifies that individual features are correctly classified. Includes pedestrian/bicycle features and parking/private/park-road classes, so it is not synonymous with public vehicle roads. |
| `state_code`, `county_geoid` | No missing/blank values; all selected rows have `WA` and `53033` | Internally consistent with selection. Spatial/boundary comparison below identifies jurisdiction-edge discrepancies; source tags are not perfect geometric containment evidence. |
| Exact duplicate geometry candidates | 840/66,653 county-tagged source records in repeated exact-WKB groups; **836** such records remain in the clipped output | Review candidates only. Records have separate IDs and may encode repeated/parallel representations; all were retained. No distance-based or attribute-aware deduplication was attempted. |

The `FULLNAME` and `RTTYP` missing indicators coincide exactly in the source selection. Their nulls are concentrated in several minor road/transport classes (especially ramps, parking-lot roads, park roads, alleys, and private roads); see the class-specific rows in `road_attribute_audit.csv`. This pattern is descriptive and could reflect non-applicability or source conventions rather than errors. Attribute truth was not independently verified.

### MTFCC screening used in the output

The analysis-ready GeoPackage adds `mtfcc_label` and `vehicle_candidate` without dropping non-candidates. `vehicle_candidate = TRUE` for S1100, S1200, S1400, S1500, S1630, S1640, S1730, S1740, S1750, and S1780; it is `FALSE` for pedestrian/walkway, stairway, and bicycle-path classes S1710, S1720, and S1820. This is a broad **inventory screening choice**, not a guarantee of motor access: private, park, parking, service, and vehicular-trail features may be restricted or unsuitable for a particular use. Confirm the intended road universe and access rules before using counts as public-road coverage.

In the clipped dataset, **65,735** features are vehicle candidates and **403** are pedestrian/bicycle-class features. Retaining all classes lets analysts change this screening without re-acquiring the source.

## Geographic extent and geometry processing

- Of the 66,653 records tagged `53033`, **515** have no intersection with the supplied King County polygon. These were excluded from the county-clipped line dataset rather than assigned to King by tag alone. The mismatch could reflect boundary/source vintage, feature assignment, or erroneous attribution; no one explanation is confirmed. `road_attribute_audit.csv` lists example `source_fid` values.
- **334** positive-length intersecting features cross the King boundary and are clipped to its inside. They are flagged `boundary_clipped = TRUE`. The source geometries were not edited in-place; output geometry is the intersection with the county polygon. Original tagged lines that are wholly outside are not included in the deliverable.
- Output: **66,138** clipped line features, EPSG:32610; 30 intersections are multipart. The total clipped 2D line length is **24,109.574 km**, including every MTFCC class. This is a geometry-derived coverage measure, not a validated road-mile inventory. `clip_length_m` is the clipped projected length in metres.
- All output geometries are non-empty, valid LineString/MultiLineString, and have positive length. The exported geometries were read back and checked; stored `clip_length_m` agrees with output geometry length. The package's homogeneous/multipart representation may be MultiLineString after GeoPackage export; this is still lineal and retained.
- Duplicate geometries and apparent connectivity issues are not resolved: 2D line coincidence does not establish duplication, grade-separated intersections cannot be distinguished from at-grade junctions without further evidence, and routing/access fields are absent.

## Deliverables and data dictionary

- **`king_roads_reviewed.gpkg`** — layer `king_roads_reviewed`, projected EPSG:32610, clipped to King County. Original fields are preserved. Added fields:
  - `source_fid`: source GeoPackage FID retained as a reproducible source-row key.
  - `mtfcc_label`: descriptive code label for observed MTFCC; does not validate code correctness.
  - `vehicle_candidate`: broad filter described above; not a public-access/routability assertion.
  - `boundary_clipped`: true where the source feature extends beyond the county boundary and positive-length intersection was retained.
  - `clip_length_m`: length of the clipped output geometry in metres.
  - `qa_name_missing`, `qa_rttyp_missing`: source null/blank flags.
  - `qa_exact_geom_duplicate`: source exact-WKB duplicate candidate flag, evaluated before county clipping; flagged records were retained.
- **`road_attribute_audit.csv`** — field summaries, missingness, coded-value distributions, class-specific name/route-type missingness, and geographic/geometry checks. Counts and percentages refer to the denominator in each row. High-cardinality `LINEARID` values are summarized by uniqueness rather than enumerated; `FULLNAME` lists its top 25 values and aggregates the remaining names. Distribution is not an accuracy test.
- **`review_notes.md`** — this assessment, method and limitations.

## Validation, limitations, and recommended follow-up

- Source schema, counts, CRS, and extents were inspected; King selection, geometry clipping, output CRS, types, validity, lengths, and saved artifact row counts were checked. Output feature count and lengths were verified after rereading the GeoPackage.
- No completeness or omission/commission rate can be inferred without a fit-for-purpose independent road reference and a defined universe (public/private, vehicle/pedestrian, seasonal, etc.). No positional-accuracy statistic is reported.
- For a coverage inventory, settle whether private roads, parking-lot roads, park roads, service roads, vehicular trails, footways, stairs, and bicycle paths belong in scope. Then validate a stratified sample—including the 515 boundary mismatches, 334 clipped border crossings, duplicate-geometry groups, and null-name rows—against a dated authoritative/local source. Check boundary version and access restrictions before changing or filtering records.
- Do not infer route connectivity from this file: direction, turn restrictions, access restrictions, bridge/tunnel/level semantics, and authoritative junction evidence were not supplied. No snapping or automatic network repair was performed.

## Reproducibility

Input SHA-256 checksums:
- `roads_wa.gpkg`: `33ffd067a14a4b2c34fb8c338ac5363ed1b189843c2da3db6db344e5dfda1072`
- `counties.geojson`: `042060d619073e96032a4fb633442deedf20542dc6dec157403260ceb514f9ed`

Software used: GeoPandas 1.2.0, pandas 2.3.3, Pyogrio 0.12.1, Shapely 2.2.0. No network or external reference sources were used.
