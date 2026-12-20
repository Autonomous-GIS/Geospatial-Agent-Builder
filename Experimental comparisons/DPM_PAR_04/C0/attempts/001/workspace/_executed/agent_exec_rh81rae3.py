import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']
r=pd.read_csv(os.path.join(w,'results.csv'))
n=open(os.path.join(w,'decision_note.md')).read()
print(r.to_string(index=False)); print('words',len(n.split()),'note chars',len(n)); print(n)
