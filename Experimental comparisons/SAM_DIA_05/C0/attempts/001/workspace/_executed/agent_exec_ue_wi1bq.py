import os
w=os.environ['AGENT_WORKSPACE']
note='''# Maricopa tract road-density audit — decision note

**Decision.** The highest defensible mapped densities mainly represent dense mapped street networks, with some amplification from small tract denominators and shared-boundary roads. The most dramatic apparent values are an artifact of assigning entire road features to every tract they touch.

**Comparable measure.** For all 1,009 Maricopa County tracts (04013), I projected the county-attributed road features and tract polygons to EPSG:26912, clipped each line to each tract, summed clipped line length, and divided by Census `ALAND` (land area). Density is km of mapped road per km² of land. Results include a deliberately naive whole-feature-per-intersecting-tract calculation, boundary-coincident length, and geometry/land-area comparison for auditability.

The maximum clipped density is **37.47 km/km²** (tract **04013420213**, 48.83 km in 1.303 km²); the next two are **29.93** and **29.88**. County median and 95th percentile are **13.44** and **19.18 km/km²**. These are genuine concentrations in the supplied linework, not tiny sliver tracts: the highest tract is area-rank 180 of 1,009, and the top ten range from 0.577 to 1.654 km² (versus a county median 2.578 km²). The top ten projected polygon areas differ from ALAND by at most 0.21%, so unusual area representation does not explain their ranking. Smaller-than-median tracts do amplify density.

Boundary handling matters. The top tract has 6.44 km (13.2%) of clipped length coincident with its boundary; excluding all such shared length still leaves **32.53 km/km²**. Across the top 101 tracts, the median boundary share is 21.7%, so this is material, but not the main explanation. By contrast, assigning whole intersecting features creates an artificial maximum of **1,150.52 km/km²** (tract 04013112521), 46.7 times its clipped length-based value. Use the clipped density for comparisons, not that naive measure.

These findings describe the supplied mapped network, not road traffic, capacity, completeness, or currentness. All road feature classes in the county-filtered input are included; shared-border roads are reported and tested separately.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()), 'files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['results.csv','analysis.py','decision_note.md']])