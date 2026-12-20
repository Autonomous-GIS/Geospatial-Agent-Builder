import json,os
p=os.path.join(os.environ['AGENT_WORKSPACE'],'skill_task_state.json')
r=json.load(open(p)); print(json.dumps({k:r[k] for k in ['objective','definitions','verified_evidence','unresolved_assumptions','validation_gates','next_action']},indent=2))