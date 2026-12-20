import subprocess,os,pandas as pd
p=subprocess.run(['python','analysis.py'],cwd=os.environ['AGENT_WORKSPACE'],capture_output=True,text=True,timeout=300)
print(p.returncode,p.stdout,p.stderr[:1000])
a=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/audit.csv');print(a[a.metric.str.contains('candidate.*duplicate')][['metric','value']].to_string(index=False))