import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: King County poverty and hospital proximity

**Conclusion:** The comparison does not support the claim that higher-poverty King County tracts are farther from recorded open hospitals. Their population-weighted mean nearest-hospital distance is **3.71 km**, compared with **4.70 km** for lower-poverty tracts; higher minus lower is **−0.99 km** (about 21% shorter). The population-weighted median distances also point the same way: **2.83 km** versus **3.92 km**.

**Method:** Poverty rate is below-poverty estimate divided by poverty-universe estimate. The tract median rate was **6.91%**; tracts at/above it were assigned to the higher-poverty group, and those below it to the lower-poverty group (247 tracts each). For each King County tract, nearest distance was calculated from its Census internal point to recorded hospitals marked OPEN in Washington (124 facilities), using WGS84 ellipsoidal geodesic distance. Group averages use tract total-population estimates as weights.

The analysis includes 494 of 495 King County tracts; one tract had an unusable poverty denominator. These are straight-line point-to-point distances, not driving distances or measures of capacity, quality, or actual access. This is a descriptive association, not a causal result or a formal spatial-significance test; spatial clustering and the quality/completeness of the recorded hospital data are not modeled. Results therefore apply to these inputs and this distance definition only.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
print('outputs',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['association_check.csv','decision_note.md','analysis.py']])