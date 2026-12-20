import os,pandas as pd
w=os.environ['AGENT_WORKSPACE']
for fn in ['tract_road_accounts.csv','length_reconciliation.csv']:
 d=pd.read_csv(os.path.join(w,fn)); print(fn,d.shape,list(d.columns)); print(d.head(2).to_string(index=False))
print('validation exists',os.path.exists(os.path.join(w,'validation.md')))
