import os,pandas as pd
W=os.environ['AGENT_WORKSPACE']
for f in ['population_claim_check.csv','decision_note.md','analysis.py']:
 p=os.path.join(W,f); print(f,os.path.getsize(p))
df=pd.read_csv(os.path.join(W,'population_claim_check.csv'));print(df.shape,df.bound.tolist());print(df[['site_scope','bound','population_people']].to_string(index=False));print('words',len(open(os.path.join(W,'decision_note.md')).read().split()))