import os,json
w=os.environ['AGENT_WORKSPACE']; p=os.path.join(w,'skill_task_state.json'); st=json.load(open(p)); st['definitions']['study_area']='Supplied tract polygons for King County (FIPS 53033); ACS population joined by 11-character GEOID. Tract vintage not specified.'; json.dump(st,open(p,'w'),indent=2)
print('validated state keys',list(json.load(open(p)).keys()))