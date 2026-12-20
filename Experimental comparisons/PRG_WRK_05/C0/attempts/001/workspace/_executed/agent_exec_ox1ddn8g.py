import os, subprocess,sys,pandas as pd
W=os.environ['AGENT_WORKSPACE']; env=os.environ.copy()
for cmd in [[sys.executable,'analysis.py'],[sys.executable,'-m','pytest','-q','test_analysis.py']]:
 p=subprocess.run(cmd,cwd=W,env=env,text=True,capture_output=True); print(p.returncode,p.stdout,p.stderr)
n=open(W+'/decision_note.md').read(); print('words',len(n.split())); print('files',[(x,os.path.getsize(W+'/'+x)) for x in ['results.csv','decision_note.md','analysis.py','test_analysis.py']]); print(n[:1600])