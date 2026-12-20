import os,pathlib,json,csv,hashlib,math
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); statepath=w/'skill_task_state.json'; state=json.loads(statepath.read_text())
rows=list(csv.DictReader(open(w/'coverage_audit.csv',newline='',encoding='utf8')))
cat={r['category']:int(r['cell_count']) for r in rows if r['record_level']=='category'}
cls={int(r['class_code']):int(r['cell_count']) for r in rows if r['record_level']=='landcover_class'}
assert sum(cat.values())==6358059
assert sum(cls.values())==6358059
assert sum(cls[c] for c in (21,22,23,24))==cat['Developed']
assert cls[11]==cat['Water'] and cat['Missing coverage']==0
assert abs(float(next(r for r in rows if r['record_level']=='developed_share')['pct_all_valid'])-25.0830009599)<1e-8
assert abs(float(next(r for r in rows if r['record_level']=='developed_share')['pct_nonwater_valid'])-25.983489)<1e-5
assert len((w/'decision_note.md').read_text().split())<=400
state['verified_evidence']['county_result']={'county_grid_cells':6358059,'valid_cells':6358059,'missing_cells':0,'developed_cells':1594792,'water_code_11_cells':220346,'other_valid_cells':4542921,'developed_pct_all_valid':25.083000959884142,'developed_pct_nonwater_valid':25.983489}
state['completed_operations']=['Inspected raster/vector metadata, bounds, CRS, nodata and observed code inventory.','Selected King County WA GEOID 53033; reprojected boundary to raster EPSG:5070 for masking.','Counted class and nodata support on source 30m categorical grid with cell-center membership; did not resample.','Computed grouped and per-class counts, estimated grid area, county/valid/nonwater proportions and generated map/note.','Validated class totals and group totals, valid+missing support, explicit developed-share denominators, note word limit, and map visually.']
state['artifacts']=[{'path':n,'sha256':hashlib.sha256((w/n).read_bytes()).hexdigest()} for n in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']]
state['validation_gates']=['PASS: valid + missing = 6,358,059 county support cells.','PASS: developed codes 21-24 sum to 1,594,792; water code 11 counted separately; other valid classes complete the valid total.','PASS: computed developed share = 25.083001% of all valid cells and 25.983489% excluding water (denominators 6,358,059 and 6,137,713).','PASS: CSV arithmetic, note <=400 words, reproducible script execution, and rendered map inspection.','LIMIT: semantic crosswalk remains conditional on source legend/version not supplied.']
statepath.write_text(json.dumps(state,indent=2))
print('county area km2',6358059*.0009,'valid',6358059,'missing',0,'water',220346,'other',4542921,'developed',1594792,'nonwater',6137713)
print('files',[(n,(w/n).stat().st_size) for n in ['coverage_audit.csv','coverage_map.png','decision_note.md','analysis.py']])
