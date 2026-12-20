import os, json, sqlite3, hashlib
from pathlib import Path
import geopandas as gpd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
src=D/'facilities_brooklyn.csv'; school=D/'schools_brooklyn.gpkg'; gpkg=W/'brooklyn_public_services.gpkg'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
con=sqlite3.connect(gpkg)
schema=[{'field':r[1],'sqlite_type':r[2],'primary_key':bool(r[5])} for r in con.execute('pragma table_info(facilities)')]
con.close()
sch=gpd.read_file(school,layer='schools_brooklyn',engine='pyogrio')
fac=gpd.read_file(gpkg,layer='facilities',engine='pyogrio')
meta={
 'title':'Brooklyn public-services facility records',
 'purpose':'Reusable, point-based inventory prepared from the broad supplied Brooklyn city-facilities listing. It represents source facility/service-site records, not a verified census of publicly owned or publicly accessible services.',
 'prepared_dataset':{'file':'brooklyn_public_services.gpkg','layer':'facilities','format':'OGC GeoPackage','sha256':sha(gpkg),'feature_records':len(fac),'geometry_type':'POINT (nullable)','crs':'EPSG:2263 — NAD83 / New York Long Island (US survey feet)','spatial_index':True},
 'source':{
   'file':'facilities_brooklyn.csv','sha256':sha(src),'records':10030,
   'provider_or_authority':'Not identified in the supplied file/sidecars; source attributes include a datasource label per row.',
   'release_or_observation_date':'Not stated in supplied materials.',
   'access_date':'Supplied locally; no acquisition date recorded.',
   'license':'Not supplied; confirm reuse terms before redistribution.',
   'source_rows_are_all_brooklyn_labelled':True,
   'distinct_datasource_values':49,
   'notable_source_fields':['uid','facname','facgroup','facsubgrp','factype','facdomain','datasource','optype','overlevel','capacity','captype']
 },
 'alternative_reviewed':{
   'file':'schools_brooklyn.gpkg','layer':'schools_brooklyn','records':len(sch),
   'crs':sch.crs.to_string(),'description':'School-only point layer with school-specific identifiers and attributes; materially narrower than a reusable, cross-service inventory.',
   'decision':'Not selected and not merged. It is a distinct thematic source and no entity crosswalk or update/version equivalence was supplied.'
 },
 'entity_and_support':{
   'record_unit':'One supplied source row per listed facility or service-site record. A row is not assumed to equal a unique physical site, organization, service program, or public-access location.',
   'identifier':'uid is retained unchanged and is unique in this input snapshot (10030/10030). Its stability across future releases is unverified. GeoPackage fid is an internal row key, not the source identifier.',
   'spatial_support':'A source point location where WKT exists; 148 source records have no source point. No site polygon, service-area geometry, service coverage, or precise positional accuracy is represented.',
   'temporal_support':'No observation/effective dates were supplied; currency cannot be assessed.',
   'borough_scope':'All records carry boro=BROOKLYN and borocode=3 in the source; no independent boundary dataset was used to validate borough membership.'
 },
 'crs_and_location':{
   'source_crs_declaration':'The CSV does not declare a CRS for WKT or xcoord/ycoord.',
   'prepared_geometry_crs':'EPSG:2263 assigned to the source WKT coordinates based on local coordinate ranges and a cross-check against the supplied latitude/longitude fields interpreted as geographic EPSG:4326.',
   'cross_check':'All 9882 non-null WKT points transformed from EPSG:2263 to EPSG:4326; maximum absolute difference from the supplied latitude/longitude fields was 1.0581402420939412e-10 degrees (each axis). This establishes internal numeric consistency, not positional accuracy or source authority.',
   'located_records':9882,'missing_geometry_records':148,
   'missing_location_handling':'No coordinates were imputed. The 148 records have blank source WKT and 0 latitude, longitude, xcoord, and ycoord in the source; geometry remains NULL and geom_status is source_geometry_missing. The source zero values are retained in their coordinate attributes.',
   'extent_of_nonnull_geometry_in_crs_units':{'min_x':972952.6487193108,'min_y':147462.5824661255,'max_x':1024150.150797367,'max_y':208598.8837108612,'units':'US survey feet'}
 },
 'processing':[
   'Retained every source row; no filtering, clipping, boundary reassignment, deduplication, category harmonization, name-based matching, or merge was performed.',
   'Parsed source geometry WKT as point geometry; removed the duplicate WKT text attribute from the output because the geometry is represented in the GeoPackage geometry column. The original input file is unchanged.',
   'Converted xcoord/ycoord comma-grouped text to REAL; latitude/longitude to REAL; capacity to INTEGER. Kept identifiers and coded geography fields as TEXT (including zipcode, BIN/BBL, tract, district and precinct codes) to preserve code formatting. Other source attributes are retained as text.',
   'Blank source attributes are represented as SQL NULL. Added geom_status to distinguish point_from_source_wkt from source_geometry_missing.',
   'No point coordinate transformation or geometry repair was applied; the geometry CRS assignment is an evidence-based inference described above.'
 ],
 'quality_and_limitations':{
   'checks':['10,030 output rows reconciled to 10,030 source rows','uid present and unique for all rows; source key set matches output','all nonblank WKT parsed to nonempty points; 148 null geometries retained','read-back confirmed EPSG:2263, POINT geometry type, spatial index, feature counts and category counts','coordinate cross-check described above'],
   'source_operator_values':{'Public':2358,'Non-public':4994,'null':2678},
   'interpretation':'The source therefore includes non-public operators and many unknown operator types; inclusion does not establish government ownership or unrestricted public access.',
   'capacity_caution':'capacity is retained as supplied (INTEGER) but is not interpreted as occupancy, service capacity, or a measured count; 9432 values are zero and captype is NULL for 9371 records.',
   'other_gaps':['No data dictionary, authoritative-source designation, release date, license, positional-accuracy statement, or update protocol was supplied.','The source labels and categories were not independently validated or normalized.','Completeness of facilities/services and temporal currency are not established.']
 },
 'schema':schema,
 'software':{'geopandas':'1.2.0','pyogrio':'0.12.1','shapely':'2.2.0'},
 'source_checksums':{'facilities_brooklyn.csv':sha(src),'schools_brooklyn.gpkg':sha(school)}
}
meta_path=W/'brooklyn_public_services_metadata.json'
meta_path.write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
readme='''# Brooklyn public-services facility records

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
'''
(W/'README_brooklyn_public_services.md').write_text(readme,encoding='utf-8')
# Compact inspectable task record per workflow requirements.
state={
 'objective':'Select the most suitable supplied city-facilities source and prepare a reusable Brooklyn public-services inventory.',
 'definitions':{'record_unit':'source facility/service-site listing; not presumed one-to-one with real-world sites/programs','primary_key':'source uid (unique in supplied snapshot; future stability unverified)','spatial_support':'source point, nullable; no service-area polygons','temporal_support':'not supplied'},
 'selected_method':'Use broad facilities_brooklyn.csv rather than school-only schools_brooklyn.gpkg; preserve all source rows/attributes and create a typed, indexed GeoPackage with source-WKT point geometry, nulls preserved, and metadata sidecar.',
 'inputs':[{'path':str(src),'rows':10030,'access_or_release_date':'not supplied','units':'xcoord/ycoord source coordinates; latitude/longitude geographic coordinates','provenance':'provided local CSV; authority/license/release date unspecified','sha256':sha(src)},{'path':str(school),'rows':600,'crs':'EPSG:4326','role':'reviewed but not selected; school-only comparator','sha256':sha(school)}],
 'verified_evidence':['Facilities CSV has 10030 rows, all Brooklyn-labelled; 25 facgroup values, seven facdomain values, 49 datasource labels; 10030 unique uid values.','School GeoPackage has 600 point features in EPSG:4326 and a school-specific schema.','9882 source WKT points parse; 148 rows lack WKT and have zero latitude/longitude/xcoord/ycoord.','EPSG:2263-to-4326 transformation agrees with supplied geographic coordinate attributes within max absolute difference 1.0581402420939412e-10 degrees.'],
 'artifacts':['brooklyn_public_services.gpkg','brooklyn_public_services_metadata.json','README_brooklyn_public_services.md'],
 'completed_operations':['No merge, filtering, identity inference, deduplication, clipping, geometry repair, or point imputation.','Parsed source WKT to POINT geometry and retained null geometries; added geom_status.','Cast coordinate fields and capacity explicitly; kept coded identifiers as text.','Wrote staged GeoPackage with spatial index; reopened and reconciled row count, UID key set, geometry null count/type/CRS, and facgroup counts.'],
 'validation_gates':{'row_reconciliation':'PASS 10030 source and output rows','key_uniqueness':'PASS 10030 non-null unique uid','geometry':'PASS 9882 source points parsed; 148 nulls preserved','crs':'PASS internal coordinate consistency check; source CRS declaration absent, EPSG:2263 documented as inferred','read_back':'PASS EPSG:2263, POINT, spatial index and row/category checks'},
 'unresolved_assumptions':['Source provider, official authority, acquisition/release date, license, field dictionary, position accuracy, update policy, and temporal currency unavailable.','Source rows may overlap physical sites or describe programs; no merge/dedup inferred.','Public accessibility/ownership not established; operator-type labels include Non-public and null.','Capacity semantics remain undefined; zeros retained.','Brooklyn geographic membership not independently boundary-tested.'],
 'next_action':'Deliver package and sidecars; confirm source license, update date, and operating definition of public services before publication or policy use.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'artifacts':{p.name:p.stat().st_size for p in [gpkg,meta_path,W/'README_brooklyn_public_services.md',W/'skill_task_state.json']},'gpkg_sha256':sha(gpkg),'metadata_sha256':sha(meta_path),'school_crs':sch.crs.to_string(),'school_rows':len(sch)},indent=2))