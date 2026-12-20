import os, json, pandas as pd
w=os.environ['AGENT_WORKSPACE']
p=os.path.join(w,'school_neighborhood_reconciliation.csv'); s=os.path.join(w,'skill_task_state.json')
print('exists',os.path.exists(p),os.path.exists(s),'bytes',os.path.getsize(p),os.path.getsize(s))
d=pd.read_csv(p); st=json.load(open(s))
print('csv rows',len(d),'IDs unique',d.nta2020.nunique(),'columns',list(d.columns))
print('sum A/B/recount',d.summary_A.sum(),d.summary_B.sum(),d.record_count_from_points.sum())
print('A/recount all same',(d.summary_A==d.record_count_from_points).all(),'B differences',d.B_minus_recount.value_counts().sort_index().to_dict(),'A/B delta',d.B_minus_A.value_counts().sort_index().to_dict())
print('state gates',st['validation_gates'])
print('state artifact path?',st['completed_operations'][-1])