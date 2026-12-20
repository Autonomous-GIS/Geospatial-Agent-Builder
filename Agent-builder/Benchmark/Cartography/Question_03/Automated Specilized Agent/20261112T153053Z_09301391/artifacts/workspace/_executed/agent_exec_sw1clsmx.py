import os
ws=os.environ['AGENT_WORKSPACE']; p=os.path.join(ws,'build_brooklyn_brief.py')
s=open(p,encoding='utf-8').read()
old="text(ax,.038,.098,'SOURCES  ·  Census ACS 2024 ACS5 API  |  NYC Open Data Parks Properties (9nt8-h7nd)  |  NYC DCP 2020 NTA boundaries (hm78-6dwm)',6.1,MUTED)"
new="text(ax,.038,.098,'SOURCE IDS (as listed in supplied metadata)  ·  Census ACS 2024 ACS5 API  |  NYC Open Data 9nt8-h7nd  |  NYC DCP 2020 NTA boundaries (hm78-6dwm)',6.1,MUTED)"
assert old in s
s=s.replace(old,new)
open(p,'w',encoding='utf-8').write(s)
exec(compile(s,p,'exec'),{})
# Record live-source access limitation without altering mapped evidence.
import json
sp=os.path.join(ws,'skill_task_state.json'); state=json.load(open(sp))
state['unresolved_assumptions'].append('A live request to the cited NYC Open Data metadata endpoints failed DNS resolution in this environment; source identifiers and semantics are taken from supplied file metadata, not independently checked against the live catalog.')
state['completed_operations'].append('Attempted live retrieval of the cited NYC Open Data catalog metadata; DNS resolution unavailable. Final brief labels source IDs as those listed in supplied metadata.')
with open(sp,'w') as f: json.dump(state,f,indent=2)
print('patched; final pdf size',os.path.getsize(os.path.join(ws,'brooklyn_older_adults_park_property_brief.pdf')))