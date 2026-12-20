import os
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: 5-km PM2.5 monitor proximity in Allegheny County

**Verdict: the claim is not supported as phrased.** A 5-km buffer is a geographic proximity screen; it does not establish that residents had their personal exposure measured. The 2024 records measure ambient PM2.5 at monitor locations, not at residents’ homes or breathing zones, and proximity alone does not establish an individual’s presence, time-activity, or exposure.

Using all 50 Pennsylvania station IDs with at least one nonmissing PM2.5 record in 2024 (including sites outside Allegheny County), 8 are coded to Allegheny. No out-of-county station’s 5-km buffer intersects Allegheny tract land. The nearest out-of-county monitor is 42-125-5, 5.321 km from the Allegheny tract boundary, so excluding external sites would not change the county result at this radius.

The 5-km union intersects 234 Allegheny tracts and fully covers 145. Based on the provided tract population estimates (county total 1,238,177), defensible tract-geography bounds are **344,316–640,196 residents (27.8%–51.7%)**: the lower bound counts populations of fully covered tracts; the upper bound counts all populations in any tract with positive-area overlap. These are bounds conditional on the tract estimates and unknown within-tract population locations—not confidence intervals or counts of individually monitored people. An area-weighted uniform-density calculation gives 496,244 (40.1%), but is only a proxy, not a bound.

Thus, it is reasonable to say that this share of the county population lives in tracts geographically associated with a monitor’s 5-km buffer, with substantial tract-level uncertainty. It is not defensible to call them residents with “measured exposure.” See `analysis.py` for reproducible filters, projection, and calculations; the CSV reports results and definitions.
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('word count',len(note.split()),'note path',os.path.join(W,'decision_note.md'))
print('outputs',[(f,os.path.getsize(os.path.join(W,f))) for f in ['population_claim_check.csv','decision_note.md','analysis.py']])