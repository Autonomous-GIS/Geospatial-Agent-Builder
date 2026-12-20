import os, subprocess, sys, json, csv, numpy as np
ws=os.environ['AGENT_WORKSPACE']; data=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py'),'--data-dir',data,'--output-dir',ws],capture_output=True,text=True)
print('exit',r.returncode,'stderr',r.stderr[-400:])
d=json.load(open(os.path.join(ws,'reconciliation_diagnostics.json')))
for k in ['tract_center_overlap_cells','county_cells_without_tract_center','tract_center_cells_outside_county','county_minus_tract_union_area_km2','tract_union_minus_county_area_km2','symmetric_difference_area_km2','tract_sum_counts','tract_sum_within_county_counts','county_direct_counts','difference_counts','county_only_class_histogram','tract_only_class_histogram']:
 print(k,d[k])
with open(os.path.join(ws,'tract_reconciliation.csv')) as f: rows=list(csv.DictReader(f))
print('CSV rows',len(rows),'tract rows',sum(r['record_type']=='TRACT' for r in rows),'columns',list(rows[0]))
# independent consistency checks from output
by={r['record_type']:r for r in rows}
assert len(rows)==45 and d['tract_count']==41
assert int(by['TRACT_SUM']['valid_pixel_count'])==sum(int(r['valid_pixel_count']) for r in rows if r['record_type']=='TRACT')
assert int(by['COUNTY_DIRECT']['developed_pixel_count'])==sum(d['direct_county_class_histogram'][str(k)] for k in [21,22,23,24])
assert abs(float(by['COUNTY_DIRECT']['developed_area_m2']) - int(by['COUNTY_DIRECT']['developed_pixel_count'])*900)<1e-8
assert int(by['TRACT_SUM_WITHIN_COUNTY_MINUS_COUNTY_DIRECT']['developed_pixel_count']) == int(by['TRACT_SUM_WITHIN_COUNTY']['developed_pixel_count'])-int(by['COUNTY_DIRECT']['developed_pixel_count'])
print('validation assertions passed')