# Brooklyn facilities analysis dataset

## Deliverables
- `brooklyn_facilities.gpkg` — primary spatial package. Layers: `facilities_bk` (facility records, EPSG:2263) and `nta2020_bk_source` (supplied boundaries, retained in EPSG:4326).
- `brooklyn_facilities_analysis.csv` — flat UTF-8 table with normalized attributes and `geometry_wkt_2263` for the point geometry. CSV has no enforced types; use `field_dictionary.csv` when importing (or use the GeoPackage for typed fields).
- `brooklyn_facilities_review.csv` — records needing attention due to missing geometry, no supplied NTA match, or a source/overlay NTA-code disagreement.
- `field_dictionary.csv` — field names, storage types, and handling notes.
- `metadata.json` — concise model, spatial reference, temporal limitation, and lineage.
- `source_manifest.json` — input file sizes and SHA-256 checksums.
- `quality_report.json` — measured counts and QC results.
- `build_brooklyn_facilities.py` — repeatable build script (reads inputs from `AGENT_DATA_DIR`, writes to `AGENT_WORKSPACE`).

## Data model and support
Each row in `facilities_bk` is one source CSV record (10,030 rows). `uid` is unique and non-null in this supplied snapshot, but its stability across versions is not established. Records are not deduplicated: multiple source records can describe the same place or share a coordinate. Geometry is a recorded point, not a site footprint. The NTA layer contains 69 supplied polygon features; the input GeoPackage row key is retained as `source_fid` (the output GeoPackage also has its own internal FID). No dataset-level publication date/vintage, license, or full field definitions were supplied. The NTA file's feature-level `:version`, `:created_at`, and `:updated_at` attributes are retained; they are not interpreted as the layer's publication date.

## Coordinate reference systems
Facility WKT points are stored in **EPSG:2263 — NAD83 / New York Long Island, US survey feet**. This assignment was tested: for all 9,882 non-null WKT points, an EPSG:2263-to-EPSG:4326 transformation agrees with the supplied longitude/latitude to within 1.1×10⁻¹⁰ degrees maximum. The source x/y text columns are rounded; their greatest difference from WKT coordinates is about 2×10⁻⁵ feet. NTA source polygons are retained in their declared **EPSG:4326** CRS. Each GeoPackage layer has its own CRS.

## Processing and interpretation
- All 10,030 source rows and all unique `uid` values are retained. Input files are unchanged.
- Source WKT is parsed as Point geometry. **148 records have null source WKT** and have 0 in source x/y and latitude/longitude. Their geometry remains null; these zeros are preserved as source attribute values and are not made into points at (0,0).
- `addressnum` remains text because the source includes address ranges and alphanumeric values. Coordinate fields are numeric; code/identifier fields (`zipcode`, `borocode`, `bin`, `bbl`, `cd`, `council`, `ct2010`, `ct2020`, `nta2010`, `nta2020`, `schooldist`, `policeprct`) are text. Thousands separators are removed, integral numeric codes are written without a trailing `.0`, and zeros remain zeros. Original source files and checksums are retained in the manifest for traceability.
- `nta2020` remains the source-supplied attribute. `nta2020_spatial` and `ntaname_spatial` are separate derived fields from a **strict point-within-polygon** join against the supplied 2020 NTA polygons, after reprojection of polygons to EPSG:2263. Each point matched at most one polygon. The result is 9,835 matches and 47 valid points with no match in supplied polygon coverage. Of the matches, 3 differ from the source `nta2020` code (all source `BK0902`, overlay `BK5591` / Prospect Park). Do not treat the overlay as an unquestioned correction; reconcile against authoritative current source documentation for the intended use.
- `nta_join_status` values: `same_as_source`, `different_from_source`, `matched_source_code_missing`, `no_polygon_match`, `no_source_geometry`.
- Capacity is retained as supplied; a value of zero is not changed to null. The meaning/units of capacity and other domain fields are not documented in the inputs.

## Quality checks performed
- Source row count, unique/non-null `uid`, borough labels/codes, schema and source missingness inspected.
- Facility geometry parsed and checked as valid Points; null geometries retained.
- Coordinate reference checked against all supplied lon/lat pairs.
- Non-standard NTA/location records are listed in `brooklyn_facilities_review.csv` for targeted follow-up.
- NTA input count, CRS, and polygon validity checked; spatial join cardinality and source-code agreement measured.
- GeoPackage was reopened from disk and row counts, UID integrity, all retained facility attributes and geometries, source NTA attributes/geometries keyed by source_fid, geometry counts/types, and per-layer CRS checked. CSV was reopened and row count checked. Detailed results are in `quality_report.json`.

## Limitations and fitness
These files are analysis-ready in the sense of typed, queryable attributes, explicit spatial reference, usable point geometry where supplied, an auditable boundary overlay, and documented lineage. They are not certified complete, authoritative, current, or positionally accurate. Source freshness, attribute semantics, licensing, update rules, and real-world entity identity are unknown. The 148 missing locations and 47 points outside the supplied NTA polygon coverage remain unresolved; no geocoding or identity merging was attempted.
