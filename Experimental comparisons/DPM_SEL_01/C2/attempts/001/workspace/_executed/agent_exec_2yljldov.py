import os,pathlib,json
out=pathlib.Path(os.environ['AGENT_WORKSPACE'])
md='''# Arizona hospital GIS dataset — methods and limitations

## Deliverables and layers

- `az_hospitals.gpkg` contains two layers in EPSG:4326:
  - `hospitals`: 144 Arizona-source rows represented as one Point per source row. All original CSV attributes are retained, along with `source_row` (1-based position in the input), `county_geom` (county determined from polygon overlay), `county_geoid` (five-character polygon GEOID), and `county_match` (whether both source county name and normalized county FIPS agree with the overlay).
  - `county_summary`: all 15 Arizona county polygons, including counties with no matching source records, with record counts and reported-bed summary fields.
- `import_checks.csv`: a 1,703-row row-level audit/check ledger for the entire source CSV, including out-of-scope records.

## Inputs and scope

The inputs were the supplied `hospitals.csv` and `counties.geojson`; no external records or geocoding were added. The table contains 1,703 rows spanning AZ, FL, PA, TX, and WA. The output includes only rows whose `state` value is `AZ` (144 records); the other 1,559 rows are explicitly marked `outside_requested_state` in the check ledger. Closed records were retained. `hospital_id` is unique in the supplied table and was retained; `source_row` preserves original row order for audit.

This is a conversion of the supplied inventory, not a confirmation that it is complete, current, or authoritative. The source provides no as-of date. The input `name` field is `Arizona` for every Arizona row, rather than an individual facility name, and was preserved without relabeling or fabrication. `staff` is null for all 144 Arizona records. `beds` is missing for 41 of the 144 records.

## Geometry and CRS decisions

Each table row is treated as one facility record and represented as a point using the named coordinate fields: x = `longitude`, y = `latitude`. No rows were grouped, exploded, deduplicated, geocoded, or dropped within Arizona. All 144 Arizona coordinate pairs parse as finite values and fall within geographic longitude/latitude ranges; there are no duplicate coordinate pairs among Arizona records. All 144 points fall within one of the supplied Arizona county polygons.

The GeoJSON declares `urn:ogc:def:crs:OGC:1.3:CRS84`; it was read as EPSG:4326, whose coordinate order used here is longitude/latitude. The CSV does **not** document coordinate CRS/datum, coordinate accuracy, or collection method. EPSG:4326 is therefore a working assignment for interoperability, supported by the longitude/latitude field names, plausible Arizona coordinate ranges, and spatial overlay with the supplied county boundaries; it is not independently verified source CRS metadata. Coordinates were not transformed. Their positional accuracy and whether they locate a facility rather than another recorded location cannot be established from these inputs.

## County matching and summaries

The Arizona subset of the supplied county polygons (selected by `STATEFP=04`) was spatially joined using point `within` polygon. `county_geom` and `county_geoid` describe the resulting polygon match; original `county` and numeric `county_fips` values remain unchanged. Two records disagree with the polygon assignment in both source county name and FIPS:

| hospital_id | source county | source county_fips | overlay county | overlay GEOID |
|---:|---|---:|---|---|
| 177585542 | Gila | 4007 | Graham | 04009 |
| 7885739 | Pima | 4019 | Pinal | 04021 |

These discrepancies were flagged, not silently corrected. County-summary counts are assigned from point-in-polygon membership, not the conflicting source county fields. Review these two positions/attributions against the inventory producer before using county-specific results as authoritative.

`county_summary` includes `hospital_records`, `open_records`, and `closed_records` (counts of source rows, not deduplicated real-world facilities), plus `beds_reported_sum`, `beds_known_records`, `beds_missing_records`, and `open_beds_reported_sum`. Bed sums include only non-null values; missing values were not treated as zero or imputed. The source contains 135 `OPEN` and 9 `CLOSED` records, and county totals reconcile to 144. Greenlee has zero matching records in this supplied table; this does not establish that the county has no hospitals.

## Checks and validation performed

`import_checks.csv` records the source row and hospital ID; state-scope inclusion; coordinate parse, finite-value, and lon/lat range tests; AZ county overlay result and source county-name/FIPS comparisons for Arizona rows; output inclusion/exclusion; ID uniqueness; duplicate coordinate check in the Arizona subset; and a review flag where county attribution differs. Overlay-specific checks are blank/not applicable for out-of-state rows. Every source row is accounted for: 144 included and 1,559 excluded by the requested state scope. All source IDs are unique; no Arizona coordinate duplicates, coordinate parse/range failures, or unmatched AZ points were found. Two county mismatches are flagged.

The GeoPackage was reopened and checked: `hospitals` has 144 Point features, `county_summary` has 15 polygon features, both report EPSG:4326, and feature IDs/counts match the expected inputs. The hospital geometry set has no null, empty, or invalid geometries; the county geometries have no null, empty, or invalid geometries. Stored point x/y values match the source longitude/latitude values, and county-summary hospital counts sum to the hospital-layer count (144), with status totals of 135 open and 9 closed. These checks confirm conversion/read-back consistency, not the accuracy, vintage, or completeness of the source inventory or coordinate CRS.

## Suggested use

Use `hospitals` for point maps and `county_summary` for choropleths or county-level labels. For metric distance/area analysis, reproject to a suitable local projected CRS first. Interpret reported-bed sums with their known/missing record counts. Resolve the two county mismatches and confirm coordinate CRS, positional meaning, and inventory date with the data provider before operational or policy conclusions.
'''
(out/'methods.md').write_text(md)
# Update inspectable work record with deliverables and verification
state=json.loads((out/'skill_task_state.json').read_text())
state['evidence'].update({'source_rows':1703,'included_AZ':144,'out_of_scope':1559,'open_records':135,'closed_records':9,'coordinate_or_geometry_rejects_AZ':0,'county_assignment_mismatches':2,'beds_missing_AZ':41,'staff_missing_AZ':144,'gpkg_layers':['hospitals (144 Points)','county_summary (15 polygons)'],'gpkg_crs_readback':'EPSG:4326'})
state['verified_artifacts']=['az_hospitals.gpkg','import_checks.csv','methods.md']
state['completed_operations']=['Inspected supplied schemas and records','Audited all source rows and spatialized Arizona records','Spatially assigned Arizona county polygons and flagged two source county disagreements','Built county summary fields from polygon-assigned point records','Wrote audit ledger and methods documentation','Reopened GeoPackage and validated layer counts, CRS, geometry quality, coordinate retention, and aggregate reconciliation']
state['unresolved_assumptions']=['Source point CRS/datum and positional accuracy are undocumented; EPSG:4326 is a working assignment only','Source inventory vintage/completeness and the semantics of the coordinate location are unverified','Two source county name/FIPS attributions conflict with point-in-polygon assignment and require review','Bed counts are missing for 41 AZ rows; staff is missing for all AZ rows; facility names are not present in the Arizona name field']
state['next_action']='Complete; deliver outputs and note unresolved source metadata/attribution caveats.'
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('wrote methods and updated task state',len(md),'characters')