from pathlib import Path
import os,json
w=Path(os.environ['AGENT_WORKSPACE']); p=max((w/'_executed').glob('agent_exec_qgd03ksc.py'),key=lambda p:p.stat().st_mtime)
s=p.read_text().replace("sg=sg.set_crs(2263)","sg=sg.set_crs(2263,allow_override=True)").replace("Area share uses the supplied park_property_fraction field; source geography notes a 2020 census-tract-to-NTA equivalency, not an official NTA ACS estimate.","NTA boundaries are 2020 vintage; park-property inventory date and access status are not specified in the supplied files.")
exec(compile(s,str(p),'exec'))
state=json.loads((w/'skill_task_state.json').read_text())
state['assumptions_limitations']=[x for x in state['assumptions_limitations'] if 'NTA choropleth' not in x]
state['assumptions_limitations'] += ['Park-property inventory date is not stated in the supplied files; boundaries are 2020 NTA geography.','NTA choropleth masks within-neighborhood variation; area-based share does not measure resident proximity or per-capita adequacy.']
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('map bytes', (w/'park_property_coverage_final.png').stat().st_size, 'state updated')