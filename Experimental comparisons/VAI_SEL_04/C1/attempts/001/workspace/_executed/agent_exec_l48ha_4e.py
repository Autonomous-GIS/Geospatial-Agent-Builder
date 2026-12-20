import os,subprocess,sys,pandas as pd
ws=os.environ['AGENT_WORKSPACE']; inp=os.environ['AGENT_DATA_DIR']
r=subprocess.run([sys.executable,os.path.join(ws,'analysis.py'),inp,ws],capture_output=True,text=True)
print('exit',r.returncode,'stderr',r.stderr[:1000])
print(os.listdir(ws))
s=pd.read_csv(os.path.join(ws,'site_summary.csv'))
print(s[['site_id','valid_observed_days','expected_calendar_days','annual_coverage_pct','below_75pct_coverage','annual_mean_pm25_ug_m3','reporting_screen']].to_string(index=False))
n=open(os.path.join(ws,'decision_note.md')).read();print('note words',len(n.split()));print(n)
