import os, subprocess, sys, json, csv
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py'),'--data-dir',data,'--output-dir',ws],capture_output=True,text=True)
print('exit',r.returncode,'stderr',r.stderr[-700:])
if r.returncode==0:
 d=json.load(open(os.path.join(ws,'reconciliation_diagnostics.json')))
 print({k:d.get(k) for k in ['tract_count','tract_center_overlap_cells','county_cells_without_tract_center','tract_center_cells_outside_county','tract_sum_counts','tract_sum_within_county_counts','county_direct_counts','difference_counts']})
 with open(os.path.join(ws,'tract_reconciliation.csv')) as f: rows=list(csv.DictReader(f))
 for row in rows[-4:]: print(row['record_type'],{k:row[k] for k in ['valid_pixel_count','land_pixel_count','developed_pixel_count','developed_area_km2','land_area_km2','developed_pct_of_land']})