import os
w=os.environ['AGENT_WORKSPACE']
note='''# Centre County hospital-buffer road comparison

## Findings
At 500 m, the rehabilitation record (ID 19316823) ranks first at 5.194 mapped road km (6.624 km/km²); psychiatric (20116828) is second at 3.302 km (4.211 km/km²), narrowly ahead of general acute care (22916803) at 3.255 km (4.152 km/km²). At 1,000 m, general acute care ranks first with 20.660 km (6.587 km/km²), rehabilitation second with 13.633 km (4.347 km/km²), and psychiatric third with 9.519 km (3.035 km/km²). These are the rankings for both length and density. From 500 m to 1,000 m, ranks change by −2 for general acute care (improves third to first), +1 for rehabilitation, and +1 for psychiatric (larger rank number is lower). Each 1,000-m buffer includes more total road, but density rises only for general acute care; equal-area buffers make the length and density ranks identical at each radius.

## Method and caveats
Used the three hospital CSV records marked OPEN in Centre County, and all mapped road classes with county_geoid 42027. WGS84 hospital points and roads were measured in UTM Zone 18N (EPSG:26918). Road centerlines were intersected with each full circular 500-m/1,000-m buffer; density is clipped road km divided by circular buffer km². All buffers lie within the county. Fully coincident road geometries (including reversed coordinate order) were counted once to avoid duplicate-feature inflation. `results.csv` gives values, ranks, percentage changes, and rank changes (negative rank change means improvement). Source dates are not supplied, and OPEN is the recorded status, not independently verified current status. Results describe mapped centerline length/density—not travel time, access, road condition, or completeness of mapping.
'''
open(w+'/decision_note.md','w').write(note)
print('word count',len(note.split()))
print(os.listdir(w))