import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']
for name in ['regional_change.csv','comparison_support.csv']:
 d=pd.read_csv(os.path.join(w,name)); print(name,d.shape,d.columns.tolist()); print('bad numeric rows',d.iloc[:,:min(5,len(d.columns))].isna().sum().sum())
print(open(os.path.join(w,'workflow.md')).read()[:1400])
print('\noutput sizes',{x:os.path.getsize(os.path.join(w,x)) for x in ['regional_change.csv','comparison_support.csv','workflow.md']})
