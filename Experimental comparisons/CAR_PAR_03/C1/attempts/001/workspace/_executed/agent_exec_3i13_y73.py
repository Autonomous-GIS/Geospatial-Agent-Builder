import os
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Pinal County poverty-rate deviations

**Map measure.** For each Pinal County census tract, poverty rate is `below_poverty_est / poverty_universe_est × 100`. The mapped value is that rate minus 20%, in **percentage points (pp)**. Blue means below the reference; red means above. The symmetric diverging scale is centered at zero; gray denotes an undefined rate.

**Result.** Of 95 tracts, 94 have valid rates: 81 are below 20% and 13 are above. Rates range from 0.0% to 42.1%; the tract-level median is 9.6% (10.4 pp below the reference). These are unweighted tract summaries, not a countywide population-weighted poverty rate.

**Data and method.** `analysis.py` filters Arizona county FIPS 021, joins the supplied ACS estimate table to tract polygons by GEOID, checks unique keys and full coverage, calculates rates only where the poverty-universe denominator is positive, and exports `map_data.csv` and this map. Missing/undefined values are not converted to zero. The map uses a symmetric diverging color scale and a local projected CRS for display.

**Caveats.** Input files are `acs_az.csv` and `tracts_az.gpkg`; the ACS vintage and estimate uncertainty are not specified/provided. Estimates therefore should not be read as current conditions or as statistically distinguishable from 20%; margins of error are not shown. The 20% value is treated as a supplied comparison benchmark, not asserted to be a policy threshold. Tract-level patterns conceal variation within tracts and do not describe individuals.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print(len(note.split()),[(f,os.path.getsize(os.path.join(w,f))) for f in ['map.png','map_data.csv','decision_note.md','analysis.py']])