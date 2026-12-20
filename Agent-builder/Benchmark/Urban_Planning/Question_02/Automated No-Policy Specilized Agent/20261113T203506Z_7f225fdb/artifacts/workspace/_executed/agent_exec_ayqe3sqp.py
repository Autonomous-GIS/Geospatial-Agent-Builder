import os,pandas as pd,json
W=os.environ['AGENT_WORKSPACE']; d=pd.read_csv(os.path.join(W,'bronx_allocation_comparison.csv')); s=json.load(open(os.path.join(W,'skill_task_state.json')))
print('delta sum',d.delta_equal_minus_pop.sum(),'state csv',s['verified_evidence']['comparison_csv'])
print(d.nlargest(4,'hypothetical_new_units_pop')[['nta2020','ntaname','estimated_residents','hypothetical_new_units_pop']].to_string(index=False))
