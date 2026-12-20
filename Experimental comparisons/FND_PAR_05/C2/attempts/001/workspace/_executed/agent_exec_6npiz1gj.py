import os,subprocess,sys,csv
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,w+'/analysis.py','--data-dir',os.environ['AGENT_DATA_DIR']],capture_output=True,text=True,timeout=240)
print(r.returncode,r.stderr[:1000])
for row in csv.DictReader(open(w+'/results.csv')):
 print({k:row[k] for k in ['threshold_deg','steep_share_of_assessed_developed_pct','steep_developed_west_third_pct','steep_developed_middle_third_pct','steep_developed_east_third_pct','county_joint_coverage_pct','developed_slope_coverage_pct']})
