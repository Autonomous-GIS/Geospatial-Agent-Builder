import os,json
w=os.environ['AGENT_WORKSPACE']
state={
 'objective':'Reconcile the supplied school feature-service and map-export GeoJSON snapshots; create a defensible local-only explorer without asserting an undocumented cause for their differences.',
 'definitions':{
  'records':'School-feature records, not unique buildings/sites; ATS is the matching entity identifier and web_id is a cross-snapshot check.',
  'spatial_support':'Point coordinates supplied in GeoJSON; displayed as a local lon/lat coordinate plot, not a measurement surface.',
  'temporal_support':'Snapshot dates are not supplied; no date or currentness claim can be made.',
  'reconciliation':'Union of records in either snapshot, matched by ATS and web_id, retaining source-presence flags; matching records compared across attributes and geometry.'},
 'selected_method':'Exact identifier matching (ATS, cross-check web_id), full property/geometry comparison for shared records; preserve snapshot-only records and do not infer the cause of omissions.',
 'required_inputs':[
  {'path':'data/web_service_features.geojson','units':'GeoJSON school point features','date':'not supplied','provenance':'provided feature-service snapshot'},
  {'path':'data/web_map_features.geojson','units':'GeoJSON school point features','date':'not supplied','provenance':'provided map-export snapshot'},
  {'path':'data/web_map_config.json','units':'local map configuration','date':'not supplied','provenance':'provided config; title Brooklyn School Explorer, local_only true'}],
 'verified_evidence':[],
 'completed_operations':[],
 'unresolved_assumptions':['Neither snapshot has an observation/update date or explicit CRS metadata.','No independent authoritative school register was provided; reconciliation establishes consistency/completeness only relative to these two snapshots.','The meaning of Geographic codes and source data lineage are not documented in the supplied files.'],
 'validation_gates':{'identifier_uniqueness':'pending','shared_attribute_geometry_equality':'pending','record_union_and_presence_flags':'pending','coordinate_property_geometry_consistency':'pending','local_explorer_readback_and_no_external_dependencies':'pending'},
 'next_action':'Generate reconciled GeoJSON, reconciliation evidence/report, and a self-contained local explorer; validate saved outputs.'}
json.dump(state,open(os.path.join(w,'skill_task_state.json'),'w'),indent=2)
print('record created')