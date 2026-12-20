import os, subprocess, pathlib, pandas as pd
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
r=subprocess.run(['python',str(w/'analysis.py')],capture_output=True,text=True)
print(r.returncode,r.stdout,r.stderr)
t=pd.read_csv(w/'results.csv');print(t[['county','indicator','value','site_count','site_day_count','record_count']].to_string(index=False))