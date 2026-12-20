import os,subprocess,pathlib
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=subprocess.run(['python',str(ws/'analysis.py')],capture_output=True,text=True,env=os.environ)
print('exit',p.returncode); print(p.stdout); print(p.stderr)
if p.returncode==0:
 import pandas as pd
 r=pd.read_csv(ws/'results.csv'); print(r.to_string(index=False)); print('spearman',r.extreme_rank.corr(r.typical_rank,method='spearman'),'kendall',r.extreme_rank.corr(r.typical_rank,method='kendall'))
