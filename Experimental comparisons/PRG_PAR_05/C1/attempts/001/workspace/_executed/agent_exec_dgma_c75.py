import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); p=w/'decision_note.md'; s=p.read_text()
s=s.replace('For the smallest land-area quartile (124 tracts; median area 0.732 km²), median absolute difference is 0 pp and the 95th percentile is 0.632 pp (maximum 3.333 pp).', 'For the smallest quartile by Census `ALAND` (124 tracts; median land area 0.685 km²), median absolute difference is 0 pp and the 95th percentile is 0.739 pp (maximum 3.333 pp).')
p.write_text(s)
statep=w/'skill_task_state.json'; st=json.loads(statep.read_text())
st['verified_evidence']['smallest_quartile_definition']='Bottom quartile by Census ALAND attribute (m²), rather than planar polygon area.'
st['verified_evidence']['smallest_quartile_median_area_km2']=0.684529
st['verified_evidence']['smallest_quartile_median_abs_difference_pp']=0.0
st['verified_evidence']['smallest_quartile_p95_abs_difference_pp']=0.7386976390937844
st['unresolved_assumptions'].append('Input geographies lack explicit vintage metadata; tract vintage is unverified.')
statep.write_text(json.dumps(st,indent=2))
print('words',len(s.split()))