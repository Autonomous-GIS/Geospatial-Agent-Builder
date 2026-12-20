import os
note='''# Centre County nearest-hospital comparison

## Finding
For 41 Centre County tracts, distances were measured from each tract’s Census internal point to the nearest recorded OPEN hospital. The county-only set contains 3 facilities; the Pennsylvania-wide set contains 264. Allowing all PA records leaves the nearest distance unchanged in 37 tracts and shortens it in 4; it never increases it. Mean nearest distance falls from 9.72 km (county-only) to 8.92 km (statewide), a mean reduction of 0.80 km (median reduction 0 km).

The largest changes occur in peripheral tracts: GEOID 42027010801 drops from 33.46 km (Centre, psychiatric; hospital ID 20116828) to 20.32 km (Clinton, general acute care; ID 8917745), a 13.14 km reduction. GEOIDs 42027010400 and 42027010300 drop by 10.30 km and 7.97 km, respectively, because a Blair County general acute care record (ID 21916686) is closer. GEOID 42027010100 drops by 1.59 km to the Clinton facility. These are geographic-neighbor effects, not calculation errors: a county boundary does not limit which facility is nearest.

## Method and interpretation
Centre County was identified by county GEOID 42027. OPEN PA hospitals were selected by state/status, and the inside-county set was spatially selected using the Centre County polygon and hospital coordinates (3 records, matching their county FIPS). Tracts were selected by Census state/county FIPS. Distances are Haversine great-circle kilometres using tract internal-point coordinates and hospital coordinates—not road, travel-time, or service-area distances. “Hospital” includes every recorded OPEN type; nearest type can therefore be psychiatric or rehabilitation rather than general acute care.

The source’s `name` field is identical (“Pennsylvania”) for all 264 PA OPEN records, so IDs, county, and type are more informative for identifying the selected record. Results describe the supplied records and coordinates, not a completeness-verified directory of currently operating facilities.
'''
open(os.environ['AGENT_WORKSPACE']+'/decision_note.md','w').write(note)
print('words',len(note.split()))
import pandas as pd
r=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/results.csv');print(r.shape,r.columns.tolist());print(r.loc[r.centre_only_minus_pa_km>0,['tract_geoid','centre_open_distance_km','pa_open_distance_km','centre_only_minus_pa_km','pa_open_hospital_county']].to_string(index=False));print('files',os.listdir(os.environ['AGENT_WORKSPACE']))