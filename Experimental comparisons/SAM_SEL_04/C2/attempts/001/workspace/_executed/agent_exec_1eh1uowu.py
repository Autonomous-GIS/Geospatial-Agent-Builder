import os,pathlib,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; s=json.loads(p.read_text())
s['completed_operations'] += ['Re-executed final analysis.py successfully; independently rechecked median, eligible GEOID set, CSV structure, group sizes and identical group memberships. Increased output rate precision to 12 decimal places for accurate reproducibility.']
s['next_action']='Final artifacts validated; provide requested files.'
p.write_text(json.dumps(s,indent=2))
print('state updated')