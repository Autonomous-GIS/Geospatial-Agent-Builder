import os, pandas as pd
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note — Harris County OPEN hospitals

**Scope.** I filtered `hospitals.csv` to Texas county FIPS **48201** (Harris County) and records whose status is `OPEN`. This yields **80 open facility records**; the county file supplies the Harris County boundary (GEOID 48201). Closed records are excluded from the map and CSV.

**How locations are counted.** A mapped-location group means records with exactly identical source latitude and longitude. This avoids inventing a distance threshold that could incorrectly merge separate nearby facilities. Here, the 80 open records resolve to **80 unique coordinate groups**: no open records have identical coordinates. Every plotted mark is at the recorded coordinate, with no jitter; the group count is therefore one at each location. The central Houston inset aids reading in the densest area. Close points can still look nearly coincident at this scale: the nearest pair is about 25 m apart. They remain separate records and separate groups, not a shared mapped location.

**Interpretation.** “OPEN” is the supplied data’s recorded status, not independent confirmation of current operating status. Coordinates and facility attributes are reproduced from the supplied file. The map shows point locations, not service areas, capacity, or road access. `map_data.csv` keeps one row per open facility and adds `location_group_id`, `facilities_at_location`, and nearest-open-facility distance in meters. `analysis.py` reproduces the map and CSV from the read-only inputs.
'''
open(W+'/decision_note.md','w').write(note)
# validate generated files/csv for count, group consistency, values
csv=pd.read_csv(W+'/map_data.csv')
print('note words',len(note.split()), 'csv shape',csv.shape,'columns',csv.columns.tolist())
print('status',csv.status.value_counts().to_dict(),'unique groups',csv.location_group_id.nunique(),'group counts',csv.facilities_at_location.value_counts().to_dict(),'nearest min/max',csv.nearest_open_facility_m.min(),csv.nearest_open_facility_m.max())
print('files',[(x,os.path.getsize(W+'/'+x)) for x in ['map.png','map_data.csv','decision_note.md','analysis.py']])