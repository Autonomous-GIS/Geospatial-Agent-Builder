import os
ws=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Travis County hospital boundary review

`analysis.py` provides `identify_open_travis_hospitals(...)` and writes `results.csv`. It selects records whose recorded state, county, and status are TX, Travis, and OPEN (case-insensitive), then measures each point's distance to the Travis County polygon boundary (GEOID `48453`). The source CSV and GeoJSON are read-only. Coordinates are transformed from EPSG:4326 to EPSG:32614 (UTM zone 14N, metres) for distance calculation.

The output contains **27** recorded OPEN hospitals. `boundary_review_0m` is true when the represented point lies exactly on the boundary (distance ≤ 0 m); `boundary_review_10m` is true within 10 m of the boundary, including either side. `within_travis_polygon` separately reports strict interior membership. The two review flags are false for all 27 hospitals; all 27 are strictly inside the polygon. The closest hospital is about **3,733.1 m** from the county boundary, so no record is close to either review threshold.

This is a proximity screen based on source coordinates and the supplied county polygon, not an independent validation of hospital location or county attribution. Boundary distances are planar projected measurements; exact 0 m depends on the geometries and coordinate precision supplied. To run: `python analysis.py [input_dir] [output_dir]` (defaults to the project `input` and script directory). The function accepts custom non-negative review distances and reads the hospital CSV in chunks.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
print('words',len(note.split()))