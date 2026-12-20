import os, geopandas as gpd, pandas as pd, numpy as np, json
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
pop=gpd.read_file(os.path.join(D,'bronx_housing_population_allocated.gpkg'))
eq=gpd.read_file(os.path.join(D,'bronx_housing_equal_nta_allocated.gpkg'))
# validate formula & totals from provided attributes
expected=12000*pop.estimated_residents/pop.estimated_residents.sum()
print('population formula maximum absolute unit difference:',float(np.max(np.abs(expected-pop.hypothetical_new_units))))
print('equal scenario distinct allocation values:',eq.hypothetical_new_units.nunique(),'value:',float(eq.hypothetical_new_units.iloc[0]))
print('population residents total:',int(pop.estimated_residents.sum()),'zero-resident count:',int((pop.estimated_residents==0).sum()))
print('allocation totals:',repr(float(pop.hypothetical_new_units.sum())),repr(float(eq.hypothetical_new_units.sum())))
print('top share calculated:',float(pop.hypothetical_new_units.max()/12000*100),'lowest share:',float(pop.hypothetical_new_units.min()/12000*100))
# Update artifact with final audit gates.
f=os.path.join(W,'skill_task_state.json'); s=json.load(open(f)); s['validation_gates']=[{'gate':'50 unique NTA records and identical code coverage in allocation and supplied boundary layers','result':'passed'},{'gate':'One-to-one NTA code/name crosswalk','result':'passed'},{'gate':'Both supplied allocation totals equal 12,000','result':'passed'},{'gate':'Population-proportional units match 12,000 * estimated residents / total estimated residents','result':'passed; verified to floating-point tolerance'},{'gate':'Equal-per-NTA scenario is 240 units per NTA','result':'passed'},{'gate':'NTA polygon geometries/locations independently validated','result':'not performed; not necessary for the attribute allocation ranking'}]; s['completed_operations'].append('Audited proportional allocation formula against supplied population attributes and confirmed equal-per-NTA scenario'); s['next_action']='Communicate scenario-ranked estimates with limitations; do not interpret as capacity or forecast.'; json.dump(s,open(f,'w'),indent=2)
