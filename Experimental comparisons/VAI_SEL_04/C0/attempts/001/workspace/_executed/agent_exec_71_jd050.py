import os,subprocess,sys,pandas as pd
w=os.environ['AGENT_WORKSPACE']; r=subprocess.run([sys.executable,os.path.join(w,'analysis.py')],capture_output=True,text=True); print(r.returncode,r.stdout,r.stderr)
s=pd.read_csv(os.path.join(w,'site_summary.csv')); print(s[['site_num','observed_days','annual_coverage_pct','annual_mean_ug_m3','below_75pct_calendar_coverage']].to_string(index=False))