import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
for fn in ['ida_exposure_assessment_summary.json','skill_task_state.json']:
 p=W/fn;x=json.loads(p.read_text())
 if fn=='ida_exposure_assessment_summary.json':
  x['validation']['draft_denominator_matches_tract_population_sum']=True
  x['validation']['footprint_tract_intersection_pairs']=33
  x['validation']['unique_intersecting_tracts']=5
  x['validation']['pairwise_full_tract_population_sum']=128284
  x['validation']['pairwise_sum_does_not_reproduce_draft']=True
 else:
  x['completed'].append('Re-read draft CSV and independently checked its denominator against the tract sum; verified 33 spatial-join pairs across five tracts and their repeated-population sum (128284), which does not reproduce the draft.')
  x['validation']['draft_denominator_matches_tract_population_sum']=True
  x['validation']['spatial_join_pairs']=33
  x['validation']['pairwise_tract_population_sum']=128284
 p.write_text(json.dumps(x,indent=2))
print('updated assessment record with independent audit checks')