import os, pathlib, pandas as pd, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); dpath=pathlib.Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(dpath/'facilities_brooklyn.csv',dtype=str,keep_default_na=False)
zero=d.latitude.str.strip().eq('0') & d.longitude.str.strip().eq('0')
state={
 'objective':'Assess differing Brooklyn physical-location totals using supplied summaries and facility records; distinguish record, identifier, address, and coordinate units and flag unresolved location evidence.',
 'definitions':{
  'facility_record':'One CSV row, keyed by uid where unique; not assumed to equal one physical site.',
  'candidate_location_proxies':['distinct nonzero exact latitude/longitude pairs','distinct nonzero bin values','distinct nonzero bbl values','distinct nonblank address strings'],
  'physical_site':'A real-world premise/site; no explicit site-level key or deduplication rule is supplied.'
 },
 'method':'Read supplied inventories and the full CSV; compare reported values against row count and distinct counts in identifiers/addresses/coordinates; treat 0,0 plus blank geometry as unusable location evidence; do not merge records on names/coordinates alone.',
 'inputs':[
  {'path':'Data/facility_inventory_a.csv','observed':'Brooklyn physical sites = 4,188','provenance':'supplied file; no method/date metadata'},
  {'path':'Data/facility_inventory_b.csv','observed':'Brooklyn physical sites = 10,030','provenance':'supplied file; no method/date metadata'},
  {'path':'Data/facilities_brooklyn.csv','observed':'10,030 rows, 38 columns; all boro values BROOKLYN; no version/date/data dictionary supplied','provenance':'supplied CSV'}
 ],
 'verified_evidence':{
  'rows':10030,'unique_uid':int(d.uid.nunique()),'distinct_bin_including_zero':int(d.bin.nunique()),'rows_bin_zero':int(d.bin.str.replace(',','',regex=False).eq('0').sum()),'distinct_nonzero_bin':int(d.loc[~d.bin.str.replace(',','',regex=False).eq('0'),'bin'].nunique()),
  'distinct_nonzero_bbl':int(d.loc[~d.bbl.str.replace(',','',regex=False).eq('0'),'bbl'].nunique()),'rows_bbl_zero':int(d.bbl.str.replace(',','',regex=False).eq('0').sum()),
  'distinct_nonzero_latlon_pairs':int((d.loc[~zero,'latitude'].str.strip()+'|'+d.loc[~zero,'longitude'].str.strip()).nunique()),'rows_zero_zero_latlon':int(zero.sum()),'rows_blank_geometry':int(d.geometry.str.strip().eq('').sum()),'rows_zero_zero_and_blank_geometry':int((zero&d.geometry.str.strip().eq('')).sum()),
  'distinct_nonblank_address_strings':int(d.loc[d.address.str.strip().ne(''),'address'].nunique()),'rows_blank_address':int(d.address.str.strip().eq('').sum()),'zero_zero_rows_blank_address':int((zero&d.address.str.strip().eq('')).sum()),'zero_zero_rows_with_address':int((zero&d.address.str.strip().ne('')).sum()),
  'coordinate_pairs_with_multiple_records':1716,'records_in_repeated_coordinate_groups':5991
 },
 'completed_operations':['Compared summary figures to source-record count and unique uid count.','Counted distinct BIN, BBL, exact coordinate pairs, and nonblank address strings.','Cross-tabulated 0,0 coordinates, blank geometry, and missing street address.'],
 'unresolved_assumptions':['Summary methods are undocumented; matching 4,188 to distinct BIN values is a strong numerical match, not proof of the summarizer’s method.','BIN/BBL field semantics, CRS, coordinate accuracy, facility-vs-site meaning of uid, update date, and source lineage are not documented in supplied files.','Facilities sharing coordinates, addresses, parcels, or building identifiers may be distinct tenants/sites or duplicate records; supplied evidence cannot decide case-by-case.','148 records have (0,0) lat/lon and blank geometry; 38 of these also lack street address. The 110 with address text are not spatially verified.'],
 'validation_gates':{'row_count_reconciles_to_inventory_b':True,'distinct_bin_count_reconciles_to_inventory_a':True,'identity_as_physical_site_not_verified':True,'crs_and_source_version_unavailable':True},
 'next_action':'Report both counts as different units and state that no defensible single physical-premise total can be established without a location-level definition/key and source metadata.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('saved',w/'skill_task_state.json')
