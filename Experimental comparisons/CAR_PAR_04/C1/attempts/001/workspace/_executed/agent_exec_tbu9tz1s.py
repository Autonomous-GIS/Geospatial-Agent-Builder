import os,subprocess,sys
ws=os.environ['AGENT_WORKSPACE']; p=subprocess.run([sys.executable,os.path.join(ws,'analysis.py')],cwd=ws,capture_output=True,text=True); print(p.returncode,p.stdout,p.stderr[-1000:])
import pandas as pd
q=pd.read_csv(os.path.join(ws,'map_data.csv')); print('records',len(q),'status',q.capacity_status.value_counts().to_dict(),'boundary false',q.loc[~q.within_pima_boundary,'hospital_id'].tolist())
print('files',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['map.png','map_data.csv','decision_note.md','analysis.py']]); print('note words',len(open(os.path.join(ws,'decision_note.md')).read().split()))