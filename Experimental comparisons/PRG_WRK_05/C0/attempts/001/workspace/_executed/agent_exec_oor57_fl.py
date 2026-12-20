import os,subprocess,sys,pandas as pd
W=os.environ['AGENT_WORKSPACE']
for args in ([sys.executable,'analysis.py'],[sys.executable,'-m','pytest','-q','test_analysis.py']):
 p=subprocess.run(args,cwd=W,text=True,capture_output=True,env=os.environ.copy()); print(args[1:],p.returncode,p.stdout,p.stderr)
n=open(W+'/decision_note.md').read(); print('word count:',len(n.split()),'csv rows',len(pd.read_csv(W+'/results.csv'))); print(n[-520:])