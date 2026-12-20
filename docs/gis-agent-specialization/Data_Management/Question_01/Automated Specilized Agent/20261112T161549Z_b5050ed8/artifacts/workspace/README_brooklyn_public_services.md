# Brooklyn public-services facility records

## Deliverables

- `brooklyn_public_services.gpkg` — GeoPackage, layer `facilities`.
- `brooklyn_public_services_metadata.json` — machine-readable provenance, CRS evidence, field schema, QA results, and limitations.

## Source choice

Selected `facilities_brooklyn.csv` (10,030 source records): it spans 25 `facgroup` values, seven `facdomain` values, and 49 `datasource` labels. The other supplied file, `schools_brooklyn.gpkg`, is a 600-feature school-only layer (EPSG:4326), and is too narrow for a cross-service inventory. It was not merged because no identity crosswalk or version equivalence was supplied.

This is best described as a **city-facilities / public-services source listing**, not a verified inventory of publicly owned or publicly accessible locations: 4,994 rows are labelled `optype=Non-public`, 2,358 `Public`, and 2,678 have no `optype` value.

## Record and geometry meaning

Each row is one source facility/service-site listing, keyed by the supplied `uid` (unique in this snapshot). A source record is not assumed to be a unique physical site, an organization, a program, or a public access point. The output retains all 10,030 rows and all supplied attributes except the duplicate WKT text column, which is represented as GeoPackage point geometry. The source files are not modified.

The geometry layer is EPSG:2263 (NAD83 / New York Long Island, US survey feet). The CSV does not declare a CRS. EPSG:2263 was inferred from the WKT coordinate ranges and checked against all 9,882 supplied nonzero latitude/longitude pairs interpreted in EPSG:4326; the maximum absolute difference was 1.0581402420939412e-10 degrees. This is a consistency test, **not** proof of positional accuracy or source authority.

There are 148 records with no WKT and zero in all four source coordinate fields (`latitude`, `longitude`, `xcoord`, `ycoord`). These records are retained with NULL geometry and `geom_status=source_geometry_missing`; no point was imputed. The other 9,882 have `geom_status=point_from_source_wkt`.

## Field handling

Original source column names and values are retained, except the WKT text is converted to the geometry column. `uid` is the source key; GeoPackage `fid` is only an internal row key. `xcoord`/`ycoord` are parsed to REAL after removing thousands separators; latitude/longitude are REAL; `capacity` is INTEGER. Identifier/code fields (for example `zipcode`, `bin`, `bbl`, `ct2010`, `ct2020`, `schooldist`, and `policeprct`) remain TEXT. Blank values become SQL NULL. A derived `geom_status` flags geometry presence.

Do not infer that `capacity=0` means zero service capacity: 9,432 values are zero and `captype` is missing on 9,371 rows, and the supplied materials do not define the field. Other source-coded zero values are retained without interpreting them as missing.

## Verification and limits

Read-back validation confirmed 10,030 rows, 10,030 unique non-null `uid`s, 9,882 POINTs, 148 NULL geometries, EPSG:2263, a GeoPackage spatial index, and source/output key and `facgroup` count reconciliation. All rows are labelled Brooklyn in the source (`boro=BROOKLYN`, `borocode=3`); no external borough boundary was supplied for independent spatial validation. No completeness, currency, positional accuracy, source authority, public accessibility, or licensing claim is made. Provider/version date, license, data dictionary, and update protocol were not provided; confirm terms and source currency before operational reuse or redistribution.

See the JSON metadata for schema, source checksums, spatial extent, processing details, and remaining QA gaps.
