import os
W=os.environ['AGENT_WORKSPACE']
note='''# Miami-Dade boundary diagnosis

**Result.** Compared the supplied Miami-Dade county polygon (GEOID 12086) with the union of 707 Florida census-tract polygons for county code 086. Areas were measured in equal-area EPSG:5070; source geometries were valid, and tract polygons showed essentially no interior area overlap. No repair, snapping, or clipping was applied.

The county polygon is **5,217.46 km²** and tract coverage is **6,188.31 km²**. They share **5,183.01 km²**: tract coverage represents **99.34%** of the county footprint, while **34.45 km² (0.66%)** of the county polygon has no tract coverage. In the other direction, **1,005.30 km²** of tract coverage lies outside the supplied county polygon (19.27% of county area; 16.25% of tract-union area). The intersection-over-union is **0.833** and the symmetric difference is **1,039.75 km²** (16.71% of the combined union).

This is asymmetric. Most of the apparent tract overhang is **Census Tract 9900**, a water-only tract (ALAND = 0) with about **820.00 km²** outside the county polygon. Thus a substantial share of the discrepancy reflects tract water geography, not necessarily competing land boundaries. Remaining overhang and the 34.45 km² county-only area still warrant source/vintage review. The supplied files do not establish legal authority or matching vintages, so these measures alone cannot resolve the county’s official boundary.

**Recommendation.** For future countywide analysis, use the supplied county polygon as the operational county footprint, after confirming it is the intended source and vintage. Clip tract geometries to that footprint when assigning tract-based analysis to the county; preserve the original tract geometries/IDs and record the clip. Do not treat all of Tract 9900’s water area as county land. If the question is specifically about Census tract coverage, retain that coverage separately and state the geography/vintage. Review the small county-only areas and coastal mismatches against authoritative metadata before legal, regulatory, or boundary-sensitive use.

See `boundary_diagnosis.csv` for the metric definitions and values. Run `analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set to reproduce it.
'''
open(os.path.join(W,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
print(os.listdir(W))