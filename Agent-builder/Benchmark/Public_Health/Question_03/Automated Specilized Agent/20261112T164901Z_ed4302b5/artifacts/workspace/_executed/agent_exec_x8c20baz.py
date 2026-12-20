import os,json
sp=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json'); st=json.load(open(sp)); st['verified_evidence'][-1]='Final paired map displays asthma and RPL_THEMES only on common complete-case tracts (both nonmissing); all other polygons gray.'; json.dump(st,open(sp,'w'),indent=2)
