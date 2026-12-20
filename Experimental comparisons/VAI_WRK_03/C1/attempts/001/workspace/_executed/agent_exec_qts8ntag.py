import os, subprocess, sys, pandas as pd
W=os.environ['AGENT_WORKSPACE']; env=os.environ.copy()
r=subprocess.run([sys.executable,os.path.join(W,'analysis.py')],env=env,capture_output=True,text=True)
print('exit',r.returncode,'stdout',r.stdout.strip(),'stderr',r.stderr.strip())
a=pd.read_csv(os.path.join(W,'capacity_account.csv'))
print('rows',len(a),'summary',a[a.row_kind=='SUMMARY'][['beds_contribution','population_2024','rate_contribution_per_1000','estimate_per_1000']].to_dict('records'))
f=a[a.row_kind=='FACILITY']; print('facility beds included',f.loc[f.included_in_centre_estimate,'recorded_beds'].sum(),'dups',f.hospital_id.duplicated().sum(),'flags',f.groupby('centre_candidate').size().to_dict())
print('all target records',f[f.centre_candidate][['hospital_id','recorded_beds','staffed_beds_field','point_in_polygon_county_fips','reported_county_fips']].to_dict('records'))