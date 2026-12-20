import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: King County tract poverty and hospital proximity

**Result:** The higher-poverty group was not farther from recorded OPEN Washington hospitals in this comparison. Its population-weighted mean nearest-hospital straight-line distance was **3.696 km**, versus **4.704 km** for lower-poverty tracts: a high-minus-low difference of **−1.008 km** (ratio **0.786**).

The groups were split at the unweighted median tract poverty rate (below-poverty estimate ÷ poverty-universe estimate) among eligible King County tracts: **6.906%**. The higher group is defined as at or above that median. Each group had 247 tracts. Population weights summed to 1,112,496 in the higher group and 1,174,675 in the lower group. One zero-population tract with an undefined poverty rate was excluded.

Distances are WGS84 ellipsoidal straight-line distances from projected-CRS tract points-on-surface to the nearest of 124 recorded OPEN Washington hospitals; no hospital type was filtered. This measures proximity, not road travel time or healthcare access. The result is a descriptive population-weighted association, not evidence of causation. No p-value is reported: this is a county-tract comparison, and tract outcomes are spatially dependent, so a naive independent-tract test would be misleading. Results depend on the facility records, tract point representation, and population/poverty estimates supplied.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
