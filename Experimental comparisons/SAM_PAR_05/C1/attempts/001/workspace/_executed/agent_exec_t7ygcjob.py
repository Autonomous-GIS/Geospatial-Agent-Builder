import os,json,textwrap
ws=os.environ['AGENT_WORKSPACE']
note='''# King County poverty and mapped-road concentration

**Finding.** Across 494 of 495 King County tracts with a positive ACS poverty-universe estimate, tract poverty rate is positively associated with road-centerline length per unit tract area (Pearson *r*=0.338; Spearman ρ=0.339). This is a moderate descriptive association, not evidence that roads cause poverty.

**Changing spatial support.** Replacing focal-tract road density with density in the non-overlapping-with-focal-tract external ring preserves a positive association at all tested distances. Pearson *r* is 0.313, 0.329, and 0.321 for 500 m, 1 km, and 2 km rings; Spearman ρ is 0.337, 0.353, and 0.353. Thus, the association does not reverse or materially change strength: tract boundaries are not the sole spatial support for the pattern, and surrounding urban/built-form context carries a similar poverty ordering. Rank association is slightly stronger at 1–2 km, while linear association is a little weaker than within tracts. Ring measures exclude roads inside the focal tract; rings overlap across tracts.

**Geographic sensitivity.** Small tracts matter. Excluding the smallest 5% of tract areas (25 tracts; cutoff 0.311 km²) reduces within-tract Pearson *r* from 0.338 to 0.276 (Spearman 0.339 to 0.291); all four measures remain positively associated. The full-county pattern therefore partly reflects compact tracts, and tract size/boundaries affect its magnitude. A very large rural tract (about 1,417 km²) also illustrates how polygon-area density depends on areal support.

Road length is a mapped-network concentration proxy—not accessibility, traffic, road width, or resident-weighted exposure. Lengths and areas were measured in UTM zone 10N; exact coincident line geometries were removed. One tract with a zero poverty-universe denominator was excluded. ACS and road vintages were not supplied. Reported p-values are descriptive only: spatial dependence, overlapping rings, and ACS estimate uncertainty are not modeled.

See `results.csv` for support- and small-tract-sensitivity summaries; `analysis.py` reproduces them. `tract_measures.csv` and `analysis_validation.json` are audit aids.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
# update task state
sp=os.path.join(ws,'skill_task_state.json'); rec=json.load(open(sp))
rec['verified_evidence']=[
 {'observation':'495 King County tracts; 494 have valid positive poverty denominators; excluded tract has poverty universe 0.','artifact':'analysis_validation.json'},
 {'observation':'Road and tract data transformed to EPSG:32610; 96,832 nearby line features, 888 exact coincident geometries removed; zero invalid road geometries and zero invalid tract geometries observed.','artifact':'analysis_validation.json'},
 {'observation':'Positive Pearson/Spearman associations on focal tracts and external rings at 500m, 1km, and 2km; descriptive results in summary CSV.','artifact':'results.csv'},
 {'observation':'Excluding smallest 5% area (cutoff 0.311351 km2) reduces within-tract Pearson r to 0.2756 and rank rho to 0.2908.','artifact':'results.csv'}]
rec['completed_operations']=['Inspected schemas and county coverage of all local inputs.','Matched King County tract polygons to ACS estimates by GEOID; excluded zero poverty-universe tract.','Projected to UTM 10N and computed mapped centerline length density for tract and 500/1000/2000 m external polygon rings.','Removed exact coincident road geometries; calculated Pearson and Spearman descriptive associations for matched full and small-area-exclusion samples.','Validated output counts, CRS, geometry validity, duplicate geometry counts and area sensitivity; wrote requested deliverables and audit files.']
rec['unresolved_assumptions']=['ACS vintage and mapped road inventory vintage/source not stated in inputs.','Road centerline length density is a mapped network concentration proxy, not access, traffic, resident-weighted exposure, or road width.','External rings overlap and are not independent territories; correlations are descriptive and p-values are not spatially adjusted.','Polygon-area density includes polygon areas irrespective of resident distribution and can be affected by water/large tract geometry; ACS sampling uncertainty is not modeled.']
rec['next_action']='Complete; review generated deliverables.'
with open(sp,'w') as f: json.dump(rec,f,indent=2)
print('word count',len(note.split()))
for f in ['results.csv','decision_note.md','analysis.py','tract_measures.csv','analysis_validation.json']:
 print(f,os.path.getsize(os.path.join(ws,f)))