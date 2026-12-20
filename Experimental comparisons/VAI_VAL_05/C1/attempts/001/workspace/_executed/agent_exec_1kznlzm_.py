import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); p=ws/'skill_task_state.json'; st=json.loads(p.read_text())
st['verified_evidence']=[
'495 King County tracts joined one-to-one to supplied population; 494 have positive population; population sum 2,287,171. ACS estimate vintage not specified.',
'Four unique physical monitor locations represented in 2024 King County records; 2,991 records have nonmissing values and one reported unit; sample_duration categories are 1 HOUR, 24 HOUR, and 24-HR BLK AVG.',
'Four physical locations have 351-361 distinct local dates with records (1,430 location-dates total); this is date presence, not verified full 24-hour coverage.',
'Four sites fall in distinct populated tracts; all site raster samples are in classes 21-24.',
'Population shares in tracts with centroid within 5/10/20/30 km: 19.90/41.27/80.62/96.56 percent; centroid-population assignment is proxy only.',
'1,596,543 of 6,640,150 sampled tract pixel centers are developed (24.04%); raster year unavailable.'
]
st['completed_operations']=['Inspected input schemas, date/county coverage, measurement units, missing-value status and sample-duration categories.','Executed analysis.py; assertions passed for four sites, 495 tract rows, complete population join, raster coverage, unique containing tracts, developed class at all monitor pixels, nonmissing measurement values, one reported unit, and nonmissing duration.','Generated site, tract and summary metrics in results.csv; authored decision note (under 400 words) with date-presence and proxy limitations.']
st['validation_gates']['observation_completeness']='Date presence counted once per physical location/local date; all 2,991 PM values nonmissing and unit consistent. Sample durations vary; cannot infer complete 24-hour coverage from date presence.'
st['validation_gates']['coverage']='Centroid-distance population shares and tract-raster developed summaries computed; nearest-site location concentration noted. Centroids are not residents.'
st['unresolved_assumptions']=['Tract centroids do not locate residents; counts of population near centroids are not resident-level buffers.','NLCD-style classes 21-24 interpreted as developed; raster vintage unavailable.','ACS vintage unavailable; population totals are supplied estimates.','Presence of any record on a local date does not establish complete 24-hour coverage; sample durations vary.','No personal monitoring, mobility, indoor infiltration, microenvironment, or validated spatial exposure model.','Proximity does not demonstrate concentration representativeness, personal dose or health effects.']
st['next_action']='Deliver the three artifacts; personal-exposure assessment would require valid exposure measurements or a calibrated, validated model and temporally aligned inputs.'
p.write_text(json.dumps(st,indent=2)+'\n')
print('state updated')