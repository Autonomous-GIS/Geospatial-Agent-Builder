import os
w=os.environ['AGENT_WORKSPACE'];p=os.path.join(w,'decision_note.md')
s=open(p).read().replace('ranged from 99.39% to 100.25%', 'ranged from 99.63% to 100.25%')
open(p,'w').write(s)
import pandas as pd
x=pd.read_csv(os.path.join(w,'tract_results.csv'))
print('rows',len(x),'unique IDs',x.GEOID.nunique(),'cols',x.columns.tolist(),'note words',len(s.split()))
print([(f,os.path.getsize(os.path.join(w,f))) for f in ['tract_results.csv','decision_note.md','analysis.py']])