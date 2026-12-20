import os
w=os.environ['AGENT_WORKSPACE']
note='''# Centre County hospital-proximity threshold check

## Decision
Reducing the straight-line proximity threshold from **10 km to 5 km** materially narrows the set of Centre County tracts classified as near a hospital. At 10 km, **29 of 41 tracts** (115,416 residents) qualify; at 5 km, **16 tracts** (70,402 residents) qualify. Thus **13 tracts and 45,014 residents** are classified near at 10 km but not at 5 km. The population counted as near falls **39.0%** relative to the 10-km result, from 72.8% to 44.4% of the county’s estimated 158,576 residents. Because the thresholds are nested, no tract is near at 5 km but not at 10 km.

## Method
For the 41 Centre County census tracts (GEOID prefix 42027), tract internal-point coordinates (`INTPTLAT/LON`) were compared to the nearest hospital among **264 records** in Pennsylvania marked `OPEN`. Distances are WGS84 ellipsoidal geodesic distances, reported in km; classifications use inclusive cutoffs (`distance <= threshold`). Population is `total_population_est` from the provided ACS table. The CSV gives the nearest facility and distance, both classifications, estimated population, and the transition category for every tract.

## Interpretation and limits
The threshold choice changes classification for a substantial set of tracts and residents; select 5 km only if that tighter definition is intended. This is a point-based straight-line proximity measure—not travel distance, travel time, hospital capacity, or proof of access. It treats all recorded OPEN hospitals equally, including any facility types in the source file, and depends on the completeness, status, coordinates, and vintage of those records and on ACS estimates. Review facility eligibility and the policy meaning of “near” before using these results for resource allocation.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
print('files',[(f,os.path.getsize(os.path.join(w,f))) for f in ['threshold_check.csv','decision_note.md','analysis.py']])
