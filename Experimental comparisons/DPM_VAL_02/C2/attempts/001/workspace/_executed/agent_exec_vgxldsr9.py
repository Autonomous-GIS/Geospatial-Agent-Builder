import pathlib,os,pandas as pd,geopandas as gpd,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(d/'hospitals.csv',dtype=str); ref=gpd.read_file(d/'counties.geojson'); a=pd.read_csv(w/'tx_hospital_county_audit.csv',dtype=str,keep_default_na=False); e=gpd.read_file(w/'tx_hospital_exceptions.gpkg',layer='hospital_exceptions')
src=h[h.state.eq('TX')].copy()
checks={
 'source_tx_count':int(len(src)),'audit_count':int(len(a)),'exception_features':int(len(e)),
 'source_audit_ID_sets_equal':bool(set(src.hospital_id)==set(a.hospital_id)),
 'audit_IDs_unique':bool(a.hospital_id.is_unique),'exception_IDs_unique':bool(e.hospital_id.is_unique),
 'exception_ID_set_matches_nonmatch_status':bool(set(e.hospital_id)==set(a.loc[a.audit_status!='MATCH','hospital_id'])),
 'name_false_rows':int((a.county_name_match=='False').sum()),'fips_false_rows':int((a.county_fips_match=='False').sum()),
 'both_false_rows':int(((a.county_name_match=='False')&(a.county_fips_match=='False')).sum()),
 'unique_spatial_candidates_all':bool(a.spatial_candidate_count.eq('1').all()),
 'county_layer_tx_features':int(ref.STATEFP.eq('48').sum()),
 'notes_has_key_counts':bool(all(s in (w/'review_notes.md').read_text() for s in ['798','777','21','6','17'])),
 'gpkg_nonempty_points':bool(len(e)>0 and e.geometry.geom_type.eq('Point').all() and str(e.crs)=='EPSG:4326')
}
print(json.dumps(checks,indent=2)); print('\nNotes:'); print((w/'review_notes.md').read_text()[:1800])
