import os,pathlib,json
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=w/'decision_note.md'; txt=p.read_text()
txt=txt.replace('Thus facilities outside the county were considered. Specialty records', 'Thus facilities outside the county were considered. A local geographic prefilter/recheck found the same four selected facilities; the nearest excluded OPEN hospital was about 11.0 km from the target tract geography. Specialty records')
p.write_text(txt)
s=w/'skill_task_state.json'; st=json.loads(s.read_text())
st['validation']['hospital_completeness_spot_check']={'method':'Rechecked all OPEN records in a 0.2-degree geographic envelope around target tracts before local projection; selected IDs matched the saved layer','nearby_open_candidates':14,'selected_sites':4,'nearest_excluded_distance_km':11.000446134042985,'status':'passed'}
s.write_text(json.dumps(st,indent=2))
print('updated note/state; note bytes',p.stat().st_size,'state bytes',s.stat().st_size)
