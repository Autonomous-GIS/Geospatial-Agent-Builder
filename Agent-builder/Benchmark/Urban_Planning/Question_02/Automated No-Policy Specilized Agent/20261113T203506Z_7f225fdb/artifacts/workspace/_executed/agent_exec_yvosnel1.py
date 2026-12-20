import os,pandas as pd,json
W=os.environ['AGENT_WORKSPACE']; p=os.path.join(W,'bronx_allocation_comparison.csv')
d=pd.read_csv(p)
s=json.load(open(os.path.join(W,'skill_task_state.json')))
print('exists/bytes/rows/columns',os.path.exists(p),os.path.getsize(p),len(d),d.columns.tolist())
print('sum units',d.hypothetical_new_units_pop.sum(),d.hypothetical_new_units_equal.sum(),'unique NTA',d.nta2020.nunique())
print('file delta sum',d.delta_equal_minus_pop.sum(),'state output',s['comparison_csv'])
print('examples')
print(d.nlargest(4,'hypothetical_new_units_pop')[['nta2020','ntaname','estimated_residents','hypothetical_new_units_pop','hypothetical_new_units_equal']].to_string(index=False))