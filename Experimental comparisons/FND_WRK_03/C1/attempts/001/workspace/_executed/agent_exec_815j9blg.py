import pandas as pd,os
W=os.environ['AGENT_WORKSPACE'];
for f in ['tract_accounts.csv','county_reconciliation.csv']:
 d=pd.read_csv(os.path.join(W,f));print(f,d.columns.tolist());print(d.head(2).to_string(index=False))