import os, pandas as pd, json
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'hypothetical_bronx_school_screen.csv'); s=os.path.join(w,'skill_task_state.json')
df=pd.read_csv(p); st=json.load(open(s)); print('artifact exists',os.path.exists(p),os.path.exists(s),'rows/cols',df.shape,'keys',list(df.columns));
valid=df.estimated_residents>0
v=df.loc[valid,'school_records_per_10000_estimated_residents']
print('readback rate check',int(valid.sum()),round(v.median(),2),round(v.min(),2),round(v.max(),2),'zero pop count',int((~valid).sum()),'units sums',round(df.hypothetical_new_units_population_proportional.sum(),3),round(df.hypothetical_new_units_equal_per_NTA.sum(),3)); print('school data fields',st['inputs'][0]); print('validation',st['validation_gates'])