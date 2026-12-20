import os,json
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'skill_task_state.json'
s=json.loads(p.read_text())
s['validation_gates']={'50_NTAs_each':True,'totals_12000':True,'unique_NTA_key_join':True,'population_input_actual_and_population_proportional_formula':True,'formula':'12,000 * estimated_residents / 1,404,779; max discrepancy from supplied allocations = 0','equal_rule':'12,000 / 50 = 240 units and 2% for every NTA','population_zero_allocations':8}
s['completed_operations'] += ['Verified population sum of 1,404,779 and exact proportional formula','Identified top and tied bottom neighborhoods; confirmed equal-per-NTA scenario is a 50-way tie']
s['verified_findings']={'population_proportional_top':{'nta2020':'BX0901','name':'Soundview-Bruckner-Bronx River','units':579.755249758147,'share_pct':4.831293747984558},'population_proportional_bottom_tie':['North & South Brother Islands','Crotona Park','Yankee Stadium-Macombs Dam Park','Claremont Park','Hart Island','Ferry Point Park-St. Raymond Cemetery','Woodlawn Cemetery','Van Cortlandt Park'],'equal_per_NTA':'All 50 neighborhoods tie at 240 units (2% each).'}
s['unresolved']='No substantive calculation issues; estimates retain assumptions and limits described in scenario metadata.'
s['next_action']='Report findings, objective-specific interpretation, and limits; explain that shares are allocations, not observed development.'
p.write_text(json.dumps(s,indent=2))
print('updated',p)