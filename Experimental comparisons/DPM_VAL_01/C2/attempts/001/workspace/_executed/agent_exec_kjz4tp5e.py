import os,pathlib,json,pandas as pd,sqlite3
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
summary=json.loads((ws/'audit_summary.json').read_text())
r=pd.read_csv(ws/'acs_integrity_report.csv',dtype='string',keep_default_na=False)
# Add explicit facts from the GeoPackage's embedded metadata; don't equate last_change with source vintage.
con=sqlite3.connect(root/'tracts_fl.gpkg')
gpkg=pd.read_sql_query("select table_name,data_type,identifier,description,last_change,min_x,min_y,max_x,max_y,srs_id from gpkg_contents where table_name='tracts'",con).iloc[0].to_dict(); con.close()
raw=pd.read_csv(root/'acs_fl.csv',dtype='string',keep_default_na=False,na_filter=False)
summary['inputs'][1]['embedded_geopackage_metadata']={k:(v.item() if hasattr(v,'item') else v) for k,v in gpkg.items()}
summary['inputs'][1]['embedded_geopackage_metadata_note']='GeoPackage gpkg_contents last_change is embedded file metadata, not evidence of Census boundary vintage or source publication date.'
summary['verified_results']['raw_empty_median_income_cells']=int(raw.median_household_income_usd_est.eq('').sum())
summary['verified_results']['income_null_interpretation']='All 110 income nulls were confirmed as empty CSV cells (not literal NA/null strings or numeric sentinel); reason is not documented.'
summary['verified_results']['boundary_bbox_wgs84']=[float(gpkg[k]) for k in ['min_x','min_y','max_x','max_y']]
new=pd.DataFrame([dict(check_id='embedded_boundary_metadata',status='NO_ISSUE_DETECTED',severity='info',scope='dataset',geoid='',county_fips='',county_name='',field='gpkg_contents.last_change / srs_id',observed_value=f"{gpkg['last_change']}; srs_id={gpkg['srs_id']}; bbox={gpkg['min_x']},{gpkg['min_y']},{gpkg['max_x']},{gpkg['max_y']}",rule='Record available embedded layer metadata for provenance and extent review.',details='last_change is GeoPackage metadata only, not a boundary vintage/source-date assertion; bbox is longitude/latitude extent.'))])
r=pd.concat([r,new],ignore_index=True)
r.to_csv(ws/'acs_integrity_report.csv',index=False)
summary['artifacts']['report_csv']='acs_integrity_report.csv'
(ws/'audit_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
state=json.loads((ws/'skill_task_state.json').read_text())
state['completed_operations'].append('Inspected embedded GeoPackage metadata and verified that all 110 median-income nulls correspond to physically empty CSV fields; recorded the embedded timestamp without interpreting it as boundary vintage.')
state['validation_gates'].append('PASS: confirmed 110 missing median-income cells are empty in raw CSV; GeoPackage embedded timestamp recorded but not treated as source vintage.')
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
# final artifact validation
rr=pd.read_csv(ws/'acs_integrity_report.csv',dtype='string',keep_default_na=False); ss=json.loads((ws/'audit_summary.json').read_text())
assert len(rr)==191 and ss['verified_results']['raw_empty_median_income_cells']==110
assert ss['verified_results']['attribute_only_keys']==ss['verified_results']['geometry_only_keys']==0
print('validated',len(rr),'rows; embedded metadata',ss['inputs'][1]['embedded_geopackage_metadata'])
