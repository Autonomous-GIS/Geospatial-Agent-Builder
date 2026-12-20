import os,json,hashlib
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']);D=Path(os.environ['AGENT_DATA_DIR'])
(W/'diag.gpkg').unlink(missing_ok=True)
inputs=[]
for name in ['facilities_brooklyn.csv','nta_brooklyn.gpkg']:
 p=D/name
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 inputs.append({'path':name,'date':'dataset-level publication/reference date unknown','bytes':p.stat().st_size,'sha256':h,'provenance':'user-supplied source file'})
outputs=['brooklyn_facilities.gpkg','brooklyn_facilities_analysis.csv','brooklyn_facilities_review.csv','README_brooklyn_facilities.md','field_dictionary.csv','metadata.json','source_manifest.json','quality_report.json','processing_run.json','build_brooklyn_facilities.py']
q=json.loads((W/'quality_report.json').read_text())
state={
 'objective':'Prepare a documented, analysis-ready Brooklyn facilities dataset from the supplied source files.',
 'definitions':{'record':'One source facilities CSV row; source uid is a unique record key in this snapshot, not an inferred physical-site identity.','spatial_support':'Recorded point geometry from source WKT in EPSG:2263; 148 rows have null WKT and remain geometry-null. Source NTA polygons are in EPSG:4326.','temporal_support':'Facility observation period and dataset publication vintage are unknown. The NTA GeoPackage feature-level :version/:created_at/:updated_at attributes are retained but not treated as dataset vintage.'},
 'selected_method':'Preserve every source record and attribute; normalize code/identifier types explicitly while retaining source zeros/nulls; retain null geometry rather than map 0,0; validate CRS against all source lon/lat; derive separate strict point-within NTA2020 assignment; package typed features, source polygons, flat CSV, issue review CSV, lineage and QC.',
 'required_inputs':inputs,
 'verified_evidence':{'facility_rows':10030,'facility_unique_nonnull_uid':10030,'source_borough':'all BROOKLYN / borocode 3','source_geometry_points':9882,'missing_source_geometry':148,'coordinate_validation':q['geometry']['coordinate_validation'],'nta_layer_features':69,'nta_layer_crs':'EPSG:4326','nta_polygon_validity':True,'nta_overlay':q['nta_overlay']},
 'verified_artifacts':outputs,
 'completed_operations':['Inspected full input schema, identifiers, coordinate fields, CRS metadata, nulls and category fields.','Parsed source WKT points with EPSG:2263; all points transformed to supplied lon/lat within recorded tolerances.','Produced typed GeoPackage facility point layer and preserved NTA source layer including its original GeoPackage row key as source_fid.','Derived nta2020_spatial and ntaname_spatial without overwriting source nta2020; generated 198-row review file for missing geometry, unmatched overlay and code mismatches.','Wrote flat CSV, data dictionary, metadata, source checksums, processing script, run metadata and QC report.','Reopened and compared all facility source attributes/geometries and NTA source attributes/geometries by source_fid; counts, key sets, CRS and geometry types passed.'],
 'unresolved_assumptions':['Dataset provider, source release/version, license, facility observation time, and the definitions/units of several attributes are not supplied.','UID stability across future versions and physical-facility identity are unknown; records and duplicate coordinates were not merged.','148 facility records have no usable source point geometry; 47 valid points do not intersect supplied NTA polygons; three source-vs-overlay NTA assignments differ.'],
 'validation_gates':{'source_record_count_and_keys':'passed: 10,030 records retained; UID unique/non-null and source key set reconciled.','typed_schema_and_null_handling':'passed: identifiers text; addressnum text for mixed formats; null geometries preserved; source zero values retained.','CRS_and_geometry':'passed: all 9,882 point coordinates tested; valid point geometry, EPSG:2263; NTA EPSG:4326 and valid.','spatial_assignment':'passed as explicitly labeled derivation: strict within predicate, no multiple matches; 9,835 matches, 47 unmatched, 3 code differences retained and flagged.','readback_and_lineage':'passed: GeoPackage reopened; facility attributes/geometries exact; NTA attributes/geometries exact by source_fid; CSV count and checksums recorded.','fitness_claim':'conditional: analysis-ready structure, not certified current, authoritative, complete, or positionally accurate.'},
 'next_action':'Deliver artifacts. For analysis depending on NTA membership, inspect brooklyn_facilities_review.csv and resolve 47 unmatched points and 3 differences with authoritative current source documentation.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('workspace deliverables:')
for name in outputs:
 p=W/name;print(name,p.stat().st_size)
print('diagnostic removed',not (W/'diag.gpkg').exists())
print('QC readback flags',q['readback'])