import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Pima County hospital proximity area

**Estimate.** Of the supplied Pima County polygon (GEOID 04019; projected area 23,791.219 km²), the estimated area within 5 km of recorded OPEN hospital locations is **784.103 km² (3.296%)**. Within 10 km it is **2,025.953 km² (8.516%)**. The exact values are in `results.csv`.

**Method.** `analysis.py` filters hospital records to status OPEN, converts all supplied point coordinates and the Pima polygon to EPSG:32612 (UTM zone 12N, metres), creates 5,000 m and 10,000 m planar buffers (16 segments per quadrant), dissolves overlapping buffers, and measures their intersection with the county polygon. Thus overlap is counted once and buffer area outside Pima is excluded. The function considers all hospital records regardless of their state/county fields, so a nearby external facility would contribute if within range. In these inputs, 21 OPEN records are within both thresholds; the nearest OPEN record administered to a county other than Pima is 13.565 km from the county boundary, so no external record contributes at 5 or 10 km.

**Checks and limitations.** Three built-in unit tests pass, including an external point, exclusion of CLOSED records, dissolving duplicate/overlapping buffers, and an empty-result case. Results are monotonic with distance and remain below county area. This is straight-line proximity to recorded point locations, not road-network travel distance or a measure of hospital capacity; it depends on the supplied boundary, status and coordinates. Buffer circles are polygonal approximations. Only recorded OPEN sites in the provided file are represented.

Run `python analysis.py --test` for tests, or `python analysis.py` to regenerate the CSV from `AGENT_DATA_DIR` into `AGENT_WORKSPACE`.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()))
print('artifacts',[(f,os.path.getsize(os.path.join(ws,f))) for f in ['results.csv','decision_note.md','analysis.py']])