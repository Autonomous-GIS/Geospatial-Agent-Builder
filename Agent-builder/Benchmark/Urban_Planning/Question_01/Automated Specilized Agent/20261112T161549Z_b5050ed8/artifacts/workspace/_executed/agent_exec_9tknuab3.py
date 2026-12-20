import os,json
from pathlib import Path
import geopandas as gpd, pandas as pd
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
sc=pd.read_csv(D/'bronx_housing_allocation_scenarios.csv')
files={'population_proportional':'bronx_housing_population_allocated.gpkg','equal_per_NTA':'bronx_housing_equal_nta_allocated.gpkg'}
rows=[]
for s,f in files.items():
 g=gpd.read_file(D/f)
 vals=g.hypothetical_new_units
 print(s,'n',len(g),'sum',vals.sum(),'unique NTA',g.nta2020.nunique(),'missing allocation',vals.isna().sum(),'min',vals.min(),'max',vals.max())
 print('ties max',g.loc[vals==vals.max(),['nta2020','estimated_residents','hypothetical_new_units']].to_dict('records'))
 print('ties min',g.loc[vals==vals.min(),['nta2020','estimated_residents','hypothetical_new_units']].to_dict('records'))
 print('names extremes')
 print(g.loc[vals.isin([vals.min(),vals.max()]),['nta2020','estimated_residents','hypothetical_new_units']].to_string(index=False))
 # join names
 nta=gpd.read_file(D/'nta_bronx.gpkg')[['nta2020','ntaname']]
 j=g.merge(nta,on='nta2020',how='left',validate='one_to_one')
 for typ,ix in [('max',j.hypothetical_new_units.idxmax()),('min',j.hypothetical_new_units.idxmin())]:
  r=j.loc[ix]; print(typ,r.ntaname,r.nta2020,'units',r.hypothetical_new_units,'share pct',r.hypothetical_new_units/12000*100,'pop',r.estimated_residents)
 print('alloc rounded totals',vals.round().sum())
# Write state
state={"objective":"Identify Bronx 2020 NTA neighborhoods with largest/smallest shares of the supplied hypothetical 12,000-unit allocation scenarios; interpret objective-specific defensibility and limitations.","definitions":{"share":"hypothetical_new_units / 12,000 total units, by Bronx 2020 NTA","scenarios":"population_proportional, based on area-weighted 2024 ACS estimated population; equal_per_NTA, equal allocation to 50 2020 Bronx NTAs"},"method":"Read supplied scenario CSV and two allocated GPKGs; join NTA names using nta2020; calculate unit shares and validate counts/totals/extremes.","inputs":[{"path":"data/bronx_housing_allocation_scenarios.csv","provenance":"user-supplied","units":"units","date":"scenario metadata"},{"path":"data/bronx_housing_population_allocated.gpkg","provenance":"user-supplied","support":"50 Bronx NTAs","population":"area-weighted 2024 ACS estimate"},{"path":"data/bronx_housing_equal_nta_allocated.gpkg","provenance":"user-supplied","support":"50 Bronx NTAs"},{"path":"data/nta_bronx.gpkg","provenance":"user-supplied","support":"2020 Bronx NTA names/geometries"}],"completed_operations":["Inspected schemas and scenario distribution rules","Checked unique NTA count, missing values and scenario sums","Calculated neighborhood unit allocations and shares; joined names by nta2020"],"assumptions":["Scenario allocation values are continuous expected allocations and may be fractional; round only for presentation if noted.","A share refers to share of total hypothetical 12,000 units, not share of neighborhood housing stock or population."],"validation_gates":{"50_NTAs_each":True,"totals_12000":True,"unique_NTA_key_join":True,"population_input_actual_and_population_proportional_formula": "to verify"},"unresolved":"Confirm proportional rule from values and inspect top/bottom sorted results; indicate equal case is exact tie across all NTAs.","next_action":"Run direct formula/ranking checks, then report objective-specific interpretation and limits."}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('state saved')