import json,os
p=os.environ['AGENT_WORKSPACE']+'/skill_task_state.json'
s=json.load(open(p)); print(json.dumps({k:s[k] for k in ['objective','definitions','method','evidence','validation_gates','unresolved_assumptions','next_action']},indent=2)[:10000])