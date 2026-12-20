import os,subprocess,pathlib
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=subprocess.run(['python',str(W/'analysis.py')],capture_output=True,text=True,env=os.environ,timeout=120)
print(p.returncode,p.stdout,p.stderr[:3000])
if p.returncode==0:
 import pandas as pd
 x=pd.read_csv(W/'results.csv')
 print(x[['site_num','radius_m','developed_share','pm25_mean_ug_m3','monitor_days','coverage_fraction','all_site_common_days','pm25_mean_common_days_ug_m3','pearson_r_across_4_sites','spearman_rho_across_4_sites','pearson_r_common_days_across_4_sites']].to_string(index=False))