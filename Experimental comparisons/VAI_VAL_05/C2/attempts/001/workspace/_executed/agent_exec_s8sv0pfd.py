import os,subprocess,sys,pandas as pd
W=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,W+'/analysis.py',os.environ['AGENT_DATA_DIR'],W],capture_output=True,text=True,timeout=240)
print(r.returncode,r.stdout)
if r.returncode: print(r.stderr)
x=pd.read_csv(W+'/results.csv')
print(x[x.metric.isin(['developed_land_fraction','developed_land_fraction_within_5km_site_buffers','developed_land_fraction_within_10km_site_buffers','developed_land_fraction_within_20km_site_buffers','monitor_site_max_pairwise_separation','internal_point_population_proxy_within_10km','tract_geography_population_lower_bound_10km','tract_geography_population_upper_bound_10km'])][['metric','value','unit','method','caveat']].to_string(index=False))