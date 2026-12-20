import os,json,pandas as pd,numpy as np
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'bronx_neighborhood_allocation_comparison.csv'); st=json.load(open(os.path.join(ws,'skill_task_state.json'))); d=pd.read_csv(p)
print('artifact exists',os.path.exists(p),'rows',len(d),'unique NTA',d.nta2020.nunique())
print('allocation totals',d.pop_units.sum(),d.equal_units.sum(),'eq values',d.equal_units.nunique(),d.equal_units.iloc[0])
print('resident total',d.estimated_residents.sum(),'delta positive/negative',d.loc[d.delta_equal_minus_pop>1e-8,'delta_equal_minus_pop'].sum(),d.loc[d.delta_equal_minus_pop < -1e-8,'delta_equal_minus_pop'].sum())
print('zero pop count and equal units',int((d.estimated_residents==0).sum()),d.loc[d.estimated_residents==0,'equal_units'].sum())
print('school total records/building code sums',d.school_record_count.sum(),d.distinct_building_codes.sum())
print('missing older share',int(d.older_adult_share_pct.isna().sum()),'per-cap NAs',int(d.equal_units_per_1000.isna().sum()))
print('recorded status',st['validation_gates'][-1], 'artifact path',p)
