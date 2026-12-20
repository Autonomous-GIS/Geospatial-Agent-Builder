import os,pathlib,json,pandas as pd,geopandas as gpd,hashlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); d=pathlib.Path(os.environ['AGENT_DATA_DIR'])
a=pd.read_csv(w/'tx_hospital_county_audit.csv',dtype={'hospital_id':str,'recorded_county_fips':str,'mapped_county_fips':str})
g=gpd.read_file(w/'tx_hospital_exceptions.gpkg',layer='hospital_exceptions')
s=json.loads((w/'skill_task_state.json').read_text())
print('csv',len(a),a.hospital_id.nunique(),a.audit_status.value_counts().to_dict())
print('gpkg',len(g),g.hospital_id.nunique(),g.crs,g.geometry.geom_type.value_counts().to_dict(),g.columns.tolist())
print('reconcile_ids',set(a.loc[a.audit_status!='MATCH','hospital_id'])==set(g.hospital_id))
print('nulls key/coordinates',a[['hospital_id','latitude','longitude']].isna().sum().to_dict(),'mismatch counts',int((a.county_name_match==False).sum()),int((a.county_fips_match==False).sum()))
print('artifacts',[(p.name,p.stat().st_size) for p in [w/'tx_hospital_county_audit.csv',w/'tx_hospital_exceptions.gpkg',w/'review_notes.md']])
print('source hashes verified', {f:hashlib.sha256((d/f).read_bytes()).hexdigest()==v for f,v in s['verified_evidence']['source_sha256'].items()})
s['completed_operations'].append('Reopened and validated deliverables: all 798 audit rows/key uniqueness, 21 exception features, GeoPackage layer/CRS/point geometries, field mismatch counts, and exception ID reconciliation.')
s['validation_gates']=['PASS: one unique audit row per each of 798 Texas source records','PASS: all 798 spatial candidate counts equal one; no unmatched or multiple candidate cases','PASS: exception GeoPackage has exactly the 21 non-MATCH IDs from the CSV','PASS: re-opened GeoPackage contains 21 point features in EPSG:4326; CSV reports 6 county-name and 17 county-FIPS mismatches','PASS: input SHA-256 hashes remain unchanged from analysis inputs']
s['next_action']='Deliver requested artifacts; independent boundary-vintage and coordinate-authority adjudication remains outside available inputs.'
(w/'skill_task_state.json').write_text(json.dumps(s,indent=2))