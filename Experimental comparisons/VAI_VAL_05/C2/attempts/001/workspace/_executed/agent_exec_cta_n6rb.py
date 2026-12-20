import os,subprocess,sys,pandas as pd
W=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,W+'/analysis.py',os.environ['AGENT_DATA_DIR'],W],capture_output=True,text=True,timeout=240)
print(r.returncode,r.stdout)
if r.returncode: print(r.stderr)
x=pd.read_csv(W+'/results.csv')
print(x[x.metric.isin(['monitor_site_max_pairwise_separation','internal_point_nearest_monitor_distance_median'])][['metric','value']].to_string(index=False))