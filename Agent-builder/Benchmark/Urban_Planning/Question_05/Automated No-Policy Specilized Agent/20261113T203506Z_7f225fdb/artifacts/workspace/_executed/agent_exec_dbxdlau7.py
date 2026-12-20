import os,json
p=os.environ['AGENT_WORKSPACE']+'/skill_task_state.json'; s=json.load(open(p))
s['inputs'][0]['crs']='EPSG:4326 (verified from file)'
s['inputs'][1]['crs']='EPSG:4326 (verified from file)'
s['inputs'][2]['crs']='EPSG:4326 (verified from file)'
s['inputs'][3]['crs']='EPSG:4326 (verified from file)'
s['unresolved_assumptions'] += ['School layer fields do not document public/private status or inventory reference date; treat 484 as supplied school-location records, not independently verified active public schools.','Population-proportional allocation values are fractional modeled units by NTA, and equal-per-NTA is 240 modeled units each; neither is parcel-feasible or an integer site plan.']
s['verified_evidence']['NTA_and_school_data_CRS']='EPSG:4326'
json.dump(s,open(p,'w'),indent=2)
print('updated')