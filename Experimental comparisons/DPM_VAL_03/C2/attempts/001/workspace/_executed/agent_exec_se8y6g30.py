import os,runpy,pandas as pd
runpy.run_path(os.environ['AGENT_WORKSPACE']+'/analysis.py',run_name='__main__')
r=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/validation.csv'); print(r[['check','status','count','denominator']].to_string(index=False)); print('note words',len(open(os.environ['AGENT_WORKSPACE']+'/decision_note.md').read().split()))